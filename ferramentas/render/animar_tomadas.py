# MEDIDAS: nao se aplica - so trajetoria de camera sobre a cena ja montada por cena_apartamento.py
"""Tomadas em movimento por comodo: renderiza quadros PNG e monta um MP4 (H.264) por tomada.

Uso: blender -b <Apartamento_R55.blend> -P animar_tomadas.py -- <pasta_saida> [preview|final|teste] [T01,T03,...]
"teste" renderiza so o primeiro e o ultimo quadro, em resolucao de previa, para conferir o enquadramento.
Camera sempre nivelada (verticais retas, como em foto de arquitetura): a altura do alvo vira deslocamento de lente.
O .blend (Apartamento_R55.blend) vem de cena_apartamento.py. Quadros ja renderizados sao pulados (pode retomar).
"""
import bpy, math, os, sys, glob
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, MODO = argv[0], (argv[1] if len(argv) > 1 else "preview")
SO = set(argv[2].split(",")) if len(argv) > 2 else None
sc = bpy.context.scene
FPS, SEG = 24, 6

# Cada tomada: (camera inicial, alvo inicial), (camera final, alvo final), lente em mm. Dolly lento com leve giro.
TOMADAS = {
    "T01_jantar_para_janela": [((2.30, 5.35, 1.38), (0.55, 2.15, 0.85)), ((2.00, 4.15, 1.30), (0.45, 2.05, 0.80)), 18],
    "T02_cozinha": [((2.25, 5.10, 1.55), (2.20, 7.00, 1.15)), ((3.10, 5.55, 1.45), (1.60, 6.85, 1.15)), 16],
    "T03_quarto": [((5.10, 1.12, 1.55), (7.20, 2.70, 0.80)), ((5.40, 1.40, 1.50), (7.20, 2.90, 0.80)), 14],
    "T04_escritorio": [((3.05, 2.60, 1.50), (4.10, 0.30, 0.85)), ((3.40, 2.35, 1.45), (3.90, 0.20, 0.95)), 16],
    "T05_banheiro": [((3.22, 4.02, 1.62), (3.20, 5.25, 0.95)), ((3.30, 4.20, 1.58), (4.40, 5.15, 1.00)), 12],
    "T06_lavanderia": [((2.80, 5.60, 1.60), (4.40, 6.75, 0.95)), ((3.40, 5.70, 1.55), (4.55, 6.70, 0.90)), 14],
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
sc.cycles.samples = 256 if MODO == "final" else 48
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if MODO == "final" else (960, 540)
sc.render.image_settings.file_format = "PNG"

for nome, ((p0, a0), (p1, a1), lente) in TOMADAS.items():
    if SO and nome.split("_")[0] not in SO:
        continue
    cd = bpy.data.cameras.new(nome); cd.lens = lente; cd.sensor_width = 36; cd.clip_start = 0.05
    cam = bpy.data.objects.new(nome, cd); sc.collection.objects.link(cam); sc.camera = cam
    pasta = os.path.join(OUT, f"{nome}_{MODO}"); os.makedirs(pasta, exist_ok=True)
    n = FPS * SEG
    for f in range(n):
        if MODO == "teste" and f not in (0, n - 1):
            continue
        alvo_png = os.path.join(pasta, f"{f:04d}.png")
        if os.path.exists(alvo_png):
            continue
        t = suave(f / (n - 1))
        pos = Vector(p0).lerp(Vector(p1), t); alvo = Vector(a0).lerp(Vector(a1), t)
        d = alvo - pos; h = Vector((d.x, d.y, 0))
        cam.location = pos; cam.rotation_euler = h.to_track_quat("-Z", "Y").to_euler()
        cd.shift_y = max(-0.3, min(0.3, lente * (d.z / h.length) / 36))
        sc.render.filepath = alvo_png
        bpy.ops.render.render(write_still=True)
        print("QUADRO", nome, f, flush=True)
    if MODO == "teste":
        continue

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
