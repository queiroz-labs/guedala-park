# MEDIDAS: nao se aplica - so trajetoria de camera sobre a cena ja montada por cena_apartamento.py
"""Walkthrough continuo do apartamento: um unico plano-sequencia da entrada ate o dormitorio.

Uso: blender -b <Apartamento_R55.blend> -P walkthrough.py -- <pasta_saida> [teste|folga|final] [amostras]
  teste: 1 quadro a cada 2 s, 640x360, e uma folha de contato; folga: confere distancia da camera ao CAD;
  final: 1920x1080, 24 fps, quadros PNG retomaveis e MP4 H.264 no fim.
Roteiro (Elias, 06/12/2026): entrada -> mesa e sala de relance -> cozinha de frente com a lavanderia ->
lavanderia -> mesa em detalhe -> sala -> corredor -> banheiro -> escritorio -> dormitorio.
Camera nivelada (verticais retas); a altura do alvo vira deslocamento de lente.
"""
import bpy, os, sys, glob, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, MODO = argv[0], (argv[1] if len(argv) > 1 else "teste")
AMOSTRAS = int(argv[2]) if len(argv) > 2 else 96
sc = bpy.context.scene
FPS = 24
OBTURADOR = 0.25  # fracao do quadro com o obturador aberto (90 graus; Elias, 06/12/2026: "reduza um pouco mais o borrão")
GIRO_MAX = 0.5  # graus de giro borrados por quadro, no maximo

# (segundo, posicao da camera, alvo, lente mm)
CHAVES = [
    (0.0, (0.12, 6.50, 1.58), (1.90, 4.70, 1.05), 16),    # porta de entrada
    (3.5, (0.50, 6.05, 1.57), (1.40, 2.80, 0.95), 16),    # relance da mesa e da sala
    (6.5, (1.75, 5.40, 1.57), (2.10, 7.00, 1.20), 15),    # vira para a cozinha
    (9.0, (2.20, 5.10, 1.56), (2.30, 7.00, 1.15), 15),    # cozinha de frente
    (12.0, (2.45, 5.72, 1.56), (4.20, 6.80, 1.00), 15),   # gira e mostra a lavanderia
    (15.5, (3.40, 5.85, 1.55), (4.55, 6.70, 0.95), 15),   # lavanderia
    (17.5, (3.70, 5.95, 1.53), (4.60, 6.65, 0.90), 16),
    (21.0, (2.30, 5.60, 1.48), (0.90, 4.70, 0.80), 18),   # volta para a mesa
    (24.5, (1.80, 5.15, 1.36), (0.85, 4.65, 0.78), 20),   # mesa em detalhe
    (28.5, (1.75, 4.15, 1.32), (0.80, 4.75, 0.78), 20),
    (32.0, (1.95, 3.75, 1.45), (0.45, 2.60, 0.90), 16),   # sala
    (36.0, (1.80, 3.30, 1.42), (1.10, 1.90, 1.00), 16),
    (38.5, (1.12, 2.80, 1.40), (2.43, 2.45, 1.07), 13),   # para de frente para o painel da TV
    (41.5, (1.12, 2.35, 1.38), (2.43, 2.50, 1.07), 13),
    (43.2, (1.75, 3.50, 1.50), (4.50, 3.55, 1.15), 15),   # vira para o corredor antes de passar pela TV
    (44.5, (2.50, 3.55, 1.55), (4.50, 3.50, 1.20), 15),   # corredor
    (47.0, (3.20, 3.58, 1.58), (3.25, 5.20, 1.10), 14),   # vira para o banheiro
    (49.5, (3.45, 4.15, 1.60), (3.05, 5.20, 1.00), 13),   # banheiro: pia
    (53.0, (3.30, 4.22, 1.60), (4.50, 5.05, 1.00), 13),   # banheiro: box
    (56.0, (3.15, 3.55, 1.58), (3.30, 1.00, 1.00), 15),   # sai e vira para o escritorio
    (59.0, (3.05, 2.60, 1.50), (4.10, 0.30, 0.85), 16),   # escritorio
    (63.0, (3.40, 2.35, 1.45), (3.90, 0.20, 0.95), 16),
    (65.5, (3.25, 1.70, 1.45), (4.85, 2.15, 0.80), 16),   # parede do sofa-cama
    (68.0, (3.20, 2.20, 1.45), (4.85, 2.30, 0.85), 16),
    (70.0, (3.08, 2.95, 1.52), (4.60, 3.60, 1.20), 15),   # sai pela porta do escritorio
    (71.5, (3.70, 3.50, 1.55), (6.20, 3.55, 1.10), 15),   # corredor, rumo ao dormitorio
    (73.7, (4.90, 3.25, 1.55), (7.00, 2.30, 0.85), 15),
    (76.7, (5.25, 2.70, 1.53), (7.10, 2.00, 0.80), 14),   # dormitorio
    (80.7, (5.30, 1.45, 1.50), (7.20, 2.80, 0.80), 14),   # canto da janela: cama e cabeceira
    (83.7, (5.35, 1.35, 1.50), (7.20, 2.90, 0.80), 14),
]
DUR = CHAVES[-1][0]
N = int(DUR * FPS) + 1


def hermite(t):
    """Catmull-Rom nao uniforme no tempo: posicao, alvo e lente suaves, sem paradas bruscas."""
    k = max(i for i in range(len(CHAVES) - 1) if CHAVES[i][0] <= t) if t < DUR else len(CHAVES) - 2
    i0, i1, i2, i3 = max(k - 1, 0), k, k + 1, min(k + 2, len(CHAVES) - 1)
    t1, t2 = CHAVES[i1][0], CHAVES[i2][0]
    u = (t - t1) / (t2 - t1)
    h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
    res = []
    for c in (1, 2, 3):
        P = lambda i: Vector(CHAVES[i][c]) if c < 3 else Vector((CHAVES[i][c], 0, 0))
        def tang(i):
            a, b = max(i - 1, 0), min(i + 1, len(CHAVES) - 1)
            if a == b or CHAVES[b][0] == CHAVES[a][0]:
                return Vector((0, 0, 0))
            return (P(b) - P(a)) / (CHAVES[b][0] - CHAVES[a][0]) * (t2 - t1)
        # chaves das pontas com tangente zero: comeca e termina parado
        m1 = tang(i1) if 0 < i1 < len(CHAVES) - 1 else Vector((0, 0, 0))
        m2 = tang(i2) if 0 < i2 < len(CHAVES) - 1 else Vector((0, 0, 0))
        res.append(h00 * P(i1) + h10 * m1 + h01 * P(i2) + h11 * m2)
    return res[0], res[1], res[2].x


cd = bpy.data.cameras.new("Walkthrough"); cd.sensor_width = 36; cd.clip_start = 0.05
cam = bpy.data.objects.new("Walkthrough", cd); sc.collection.objects.link(cam); sc.camera = cam


def _guinada_bruta(t):
    pos, alvo, _ = hermite(min(max(t, 0), DUR))
    return math.atan2(alvo.y - pos.y, alvo.x - pos.x)


def _dif(a, b):
    return (b - a + math.pi) % (2 * math.pi) - math.pi


# Viradas em que o alvo passa perto da camera e o giro dispara (ate 35 graus por quadro): nesses trechos a direcao
# do olhar e reinterpolada no angulo, de ponta a ponta, com a mesma velocidade de giro nas emendas.
VIRADAS = [(3.5, 7.0), (17.5, 21.0), (52.5, 56.0)]
_VIR = []
for ta, tb in VIRADAS:
    passos = int((tb - ta) * 96)
    giro = sum(_dif(_guinada_bruta(ta + (tb - ta) * i / passos), _guinada_bruta(ta + (tb - ta) * (i + 1) / passos))
               for i in range(passos))
    e = 1 / 96
    m0 = _dif(_guinada_bruta(ta - e), _guinada_bruta(ta + e)) / (2 * e) * (tb - ta)
    m1 = _dif(_guinada_bruta(tb - e), _guinada_bruta(tb + e)) / (2 * e) * (tb - ta)
    _VIR.append((ta, tb, _guinada_bruta(ta), giro, m0, m1))


def guinada(t):
    for ta, tb, y0, giro, m0, m1 in _VIR:
        if ta < t < tb:
            u = (t - ta) / (tb - ta)
            return y0 + (u**3 - 2*u**2 + u) * m0 + (-2*u**3 + 3*u**2) * giro + (u**3 - u**2) * m1
    return _guinada_bruta(t)


def _olhar_bruto(t):
    """Deslocamento de lente (inclinacao) e distancia de foco tirados do alvo."""
    pos, alvo, lente = hermite(min(max(t, 0), DUR))
    d = alvo - pos; hl = Vector((d.x, d.y, 0)).length
    return max(-0.3, min(0.3, lente * (d.z / hl) / 36)), max(0.5, hl)


# Na virada da entrada (3,5-7 s) o alvo passa a ~0,5 m da camera e d.z/hl dispara: a imagem "despencava" para o chao
# e o foco ia a 0,5 m. Ali inclinacao e foco seguem uma curva suave entre as pontas, com a mesma derivada nas emendas
# (Elias, 06/12/2026: "do segundo 4 para o 5 a camera sofre uma queda brusca").
OLHAR_SUAVE = [(3.5, 7.0)]
_OLH = []
for ta, tb in OLHAR_SUAVE:
    e = 1 / 96
    a, b = _olhar_bruto(ta), _olhar_bruto(tb)
    da = [(x2 - x1) / (2 * e) * (tb - ta) for x1, x2 in zip(_olhar_bruto(ta - e), _olhar_bruto(ta + e))]
    db = [(x2 - x1) / (2 * e) * (tb - ta) for x1, x2 in zip(_olhar_bruto(tb - e), _olhar_bruto(tb + e))]
    _OLH.append((ta, tb, a, b, da, db))


def olhar(t):
    for ta, tb, a, b, da, db in _OLH:
        if ta < t < tb:
            u = (t - ta) / (tb - ta)
            h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
            return tuple(h00 * a[i] + h10 * da[i] + h01 * b[i] + h11 * db[i] for i in range(2))
    return _olhar_bruto(t)


def posicionar(f, anterior=None):
    pos, alvo, lente = hermite(f / FPS)
    d = alvo - pos; hl = Vector((d.x, d.y, 0)).length; g = guinada(f / FPS)
    h = Vector((math.cos(g) * hl, math.sin(g) * hl, 0))
    q = h.to_track_quat("-Z", "Y")
    cam.location = pos; cam.rotation_euler = q.to_euler("XYZ", anterior) if anterior else q.to_euler()
    cd.lens = lente; cd.shift_y, cd.dof.focus_distance = olhar(f / FPS)
    return pos


def obturador(f, limite=GIRO_MAX):
    """Obturador de 90 graus, encurtado nos giros rapidos: o borrao fica em ate `limite` graus por quadro."""
    g = abs(math.degrees((guinada((f + 0.5) / FPS) - guinada((f - 0.5) / FPS) + math.pi) % (2 * math.pi) - math.pi))
    return OBTURADOR if g * OBTURADOR <= limite else limite / g


def chavear():
    """Grava a camera em cada quadro (desfoque de movimento precisa da trajetoria animada)."""
    ant = None
    for f in range(N):
        posicionar(f, ant); ant = cam.rotation_euler.copy()
        for alvo_, campo in ((cam, "location"), (cam, "rotation_euler"), (cd, "lens"), (cd, "shift_y"), (cd.dof, "focus_distance")):
            alvo_.keyframe_insert(campo, frame=f)


if MODO == "giro":  # lista os quadros com obturador encurtado (giros rapidos)
    print("GIRO", [f for f in range(N) if obturador(f) < OBTURADOR], flush=True)
    sys.exit(0)

if MODO == "folga":
    # Distancia horizontal da camera a qualquer superficie (paredes, portas, moveis), a cada 1/4 s.
    for o in sc.objects:
        if not o.hide_render:
            o.hide_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(0, N, 6):
        pos = posicionar(f); menor, quem = 9, ""
        for k in range(16):
            a = 2 * math.pi * k / 16
            for dz in (0.0, -0.15, 0.12):
                ok, loc, n, i, ob, m = sc.ray_cast(dg, pos, Vector((math.cos(a), math.sin(a), dz)).normalized(), distance=2)
                if ok and (loc - pos).length < menor:
                    menor, quem = (loc - pos).length, ob.name
        ok, loc, n, i, ob, m = sc.ray_cast(dg, pos, Vector((0, 0, -1)), distance=3)
        dentro = ok and n.z < -0.5  # bateu na face de baixo: camera dentro de um solido
        aviso = " <<<" if menor < 0.18 or dentro else ""
        print(f"FOLGA t={f / FPS:5.2f}s pos=({pos.x:.2f},{pos.y:.2f},{pos.z:.2f}) min={menor:.2f} {quem[:40]}{' DENTRO' if dentro else ''}{aviso}")
    sys.exit(0)

# Hall do predio, ilustrativo: so para a porta de entrada aberta nao mostrar o terreno do cenario.
def bloco(nome, x0, y0, z0, x1, y1, z1, mat):
    bpy.ops.mesh.primitive_cube_add(location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = nome; o.scale = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    o.data.materials.append(mat)
piso_hall = bpy.data.materials.new("Piso_hall_ilustrativo"); piso_hall.use_nodes = True
piso_hall.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.30, 0.28, 1)
bloco("Hall_parede_ilustrativa", -1.70, 4.80, 0.0, -1.50, 8.20, 2.70, bpy.data.materials["Parede"])
bloco("Hall_piso_ilustrativo", -1.70, 4.80, -0.06, -0.16, 8.20, -0.005, piso_hall)
bloco("Hall_teto_ilustrativo", -1.70, 4.80, 2.60, -0.16, 8.20, 2.70, bpy.data.materials["Parede"])

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices:
    dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"
sc.render.fps = FPS
sc.render.use_persistent_data = True  # nao reconstroi a cena a cada quadro
# Como uma camera de verdade: obturador de 90 graus e profundidade de campo leve (f/6.3, foco no alvo).
sc.render.use_motion_blur = MODO == "final"; sc.render.motion_blur_shutter = OBTURADOR
cd.dof.use_dof = True; cd.dof.aperture_fstop = 6.3
if os.environ.get("WALK_EXTRA"):  # parte 2: paradas com portas e gavetas (walkthrough_moveis.py)
    exec(open(os.environ["WALK_EXTRA"], encoding="utf-8").read(), globals())
chavear()
sc.cycles.use_adaptive_sampling = True
sc.cycles.samples = 24 if MODO == "teste" else AMOSTRAS
sc.render.resolution_x, sc.render.resolution_y = (640, 360) if MODO == "teste" else (1920, 1080)
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
pasta = os.path.join(OUT, f"walkthrough_{MODO}"); os.makedirs(pasta, exist_ok=True)
quadros = range(0, N, FPS * 2) if MODO == "teste" else range(N)
if os.environ.get("WALK_QUADROS"):  # ex.: "84-168:12,420-504:12" para conferir so um trecho
    quadros = [f for p in os.environ["WALK_QUADROS"].split(",") for a, b, k in [p.replace(":", "-").split("-")]
               for f in range(int(a), int(b) + 1, int(k))]
for f in quadros:
    png = os.path.join(pasta, f"{f:04d}.png")
    if os.path.exists(png) and os.path.getsize(png) > 1000:
        continue
    sc.render.motion_blur_shutter = obturador(f)
    sc.frame_set(f)
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)
    print("QUADRO", f, "de", N, flush=True)

if MODO == "teste":
    sys.exit(0)

ed = bpy.data.scenes.new("Montagem_walkthrough")
ed.render.fps = FPS; ed.render.resolution_x, ed.render.resolution_y = 1920, 1080
ed.render.resolution_percentage = 100
se = ed.sequence_editor_create()
arquivos = sorted(os.path.basename(p) for p in glob.glob(os.path.join(pasta, "*.png")))
strips = se.strips if hasattr(se, "strips") else se.sequences
st = strips.new_image("quadros", os.path.join(pasta, arquivos[0]), 1, 1)
for a in arquivos[1:]:
    st.elements.append(a)
ed.frame_start, ed.frame_end = 1, len(arquivos)
ed.view_settings.view_transform = "Standard"
if hasattr(ed.render.image_settings, "media_type"):
    ed.render.image_settings.media_type = "VIDEO"
ed.render.image_settings.file_format = "FFMPEG"
ed.render.ffmpeg.format = "MPEG4"; ed.render.ffmpeg.codec = "H264"
ed.render.ffmpeg.constant_rate_factor = "HIGH"
ed.render.filepath = os.path.join(OUT, "Walkthrough_R55.mp4")
bpy.ops.render.render(animation=True, scene=ed.name)
print("VIDEO", ed.render.filepath)
