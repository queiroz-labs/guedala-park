# MEDIDAS: nao se aplica - so trajetoria de camera sobre a cena ja montada por cena_apartamento.py
"""Tomada em movimento da sala: renderiza quadros PNG e monta um MP4 (H.264).

Uso: blender -b <Apartamento_R55.blend> -P animar_sala.py -- <pasta_saida> [preview|final]
O .blend (Apartamento_R55.blend) vem de cena_apartamento.py. Quadros ja renderizados sao pulados (pode retomar).
"""
import bpy, math, os, sys, glob
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, MODO = argv[0], (argv[1] if len(argv) > 1 else "preview")
sc = bpy.context.scene
FPS, SEG = 24, 6

# T01: entra pelo jantar e se aproxima devagar do sofa e da janela (dolly com leve giro).
TOMADAS = {
    "T01_jantar_para_janela": [((2.30, 5.35, 1.38), (0.55, 2.15, 0.85)),
                               ((2.00, 4.15, 1.30), (0.45, 2.05, 0.80))],
}


def suave(t):
    return t * t * (3 - 2 * t)


# As preferencias de GPU nao ficam no .blend: sem isto o Cycles cai na CPU.
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices:
    dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"
sc.render.fps = FPS
sc.cycles.samples = 48 if MODO == "preview" else 256
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if MODO == "preview" else (1920, 1080)
sc.render.image_settings.file_format = "PNG"

for nome, ((p0, a0), (p1, a1)) in TOMADAS.items():
    cd = bpy.data.cameras.new(nome); cd.lens = 18; cd.sensor_width = 36; cd.clip_start = 0.05
    cam = bpy.data.objects.new(nome, cd); sc.collection.objects.link(cam); sc.camera = cam
    pasta = os.path.join(OUT, f"{nome}_{MODO}"); os.makedirs(pasta, exist_ok=True)
    n = FPS * SEG
    for f in range(n):
        alvo_png = os.path.join(pasta, f"{f:04d}.png")
        if os.path.exists(alvo_png):
            continue
        t = suave(f / (n - 1))
        pos = Vector(p0).lerp(Vector(p1), t); alvo = Vector(a0).lerp(Vector(a1), t)
        cam.location = pos; cam.rotation_euler = (alvo - pos).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = alvo_png
        bpy.ops.render.render(write_still=True)
        print("QUADRO", nome, f, flush=True)

    # Montagem: sequencia PNG -> MP4 H.264 pelo editor de video do proprio Blender.
    ed = bpy.data.scenes.new("Montagem_" + nome)
    ed.render.fps = FPS; ed.render.resolution_x = sc.render.resolution_x; ed.render.resolution_y = sc.render.resolution_y
    ed.render.resolution_percentage = 100
    se = ed.sequence_editor_create()
    arquivos = sorted(os.path.basename(p) for p in glob.glob(os.path.join(pasta, "*.png")))
    strips = se.strips if hasattr(se, "strips") else se.sequences
    st = strips.new_image("quadros", os.path.join(pasta, arquivos[0]), 1, 1)
    for a in arquivos[1:]:
        st.elements.append(a)
    ed.frame_start, ed.frame_end = 1, len(arquivos)
    ed.view_settings.view_transform = "Standard"
    if hasattr(ed.render.image_settings, "media_type"):  # Blender 5: escolher video antes do formato
        ed.render.image_settings.media_type = "VIDEO"
    ed.render.image_settings.file_format = "FFMPEG"
    ed.render.ffmpeg.format = "MPEG4"; ed.render.ffmpeg.codec = "H264"
    ed.render.ffmpeg.constant_rate_factor = "HIGH"
    ed.render.filepath = os.path.join(OUT, f"{nome}_{MODO}.mp4")
    bpy.context.window_manager  # garante contexto em modo -b
    bpy.ops.render.render(animation=True, scene=ed.name)
    print("VIDEO", ed.render.filepath)
