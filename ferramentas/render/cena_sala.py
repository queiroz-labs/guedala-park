# MEDIDAS: nao se aplica - so aparencia (materiais, luz, camera) sobre a geometria R55 exportada; nenhuma cota nova
"""Monta a cena realista da sala no Blender a partir do R55.glb e renderiza as vistas de teste.

Uso: blender -b -P cena_sala.py -- <glb> <pasta_texturas> <pasta_saida> [preview|final]
"""
import bpy, bmesh, math, sys, mathutils, re, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, TEX, OUT = argv[0], argv[1], argv[2]
MODO = argv[3] if len(argv) > 3 else "preview"
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == "MESH"]


def bbox(o):
    ps = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in ps) for i in range(3)]), Vector([max(p[i] for p in ps) for i in range(3)])


# 1. Copias identicas exportadas duas vezes (mesmo nome base e mesma caixa): ficam so uma, evita z-fighting.
vistos = {}
for o in list(meshes):
    a, b = bbox(o)
    chave = (re.sub(r"\.\d{3}$", "", o.name), tuple(round(v, 4) for v in (*a, *b)), len(o.data.vertices))
    if chave in vistos:
        bpy.data.objects.remove(o)
    else:
        vistos[chave] = o
meshes = [o for o in sc.objects if o.type == "MESH"]

# 2. Marcadores tecnicos, gabaritos e reservas transparentes nao aparecem no video.
OCULTAR = re.compile(r"Minifix|marcador|Trava T51|gabarito|Ponta_sofa|Reserva hidr|Vazio útil|Corpo carregado|reserva371|"
                     r"Freio superior|Faixa de suporte|Contenção removível", re.I)
VIDRO = re.compile(r"Folha_Vidro|vidro|Box_transparente|Espelho", re.I)


def cor_alpha(m):
    n = m.node_tree.nodes.get("Principled BSDF")
    return tuple(n.inputs["Base Color"].default_value), n.inputs["Alpha"].default_value


for o in list(meshes):
    mats = [m for m in o.data.materials if m]
    transp = any(cor_alpha(m)[1] < 0.6 for m in mats)
    if OCULTAR.search(o.name) or (transp and not VIDRO.search(o.name)):
        bpy.data.objects.remove(o)
meshes = [o for o in sc.objects if o.type == "MESH"]

# 3. Corte da construcao ("PI"): separa piso, paredes e topo pelas normais das faces.
pi = next(o for o in meshes if o.name.startswith("PI - corte"))
me = pi.data
for nome in ("Parede_AlgodaoEgipcio", "Piso_vinilico", "Topo_parede"):
    me.materials.append(bpy.data.materials.new(nome))
bm = bmesh.new(); bm.from_mesh(me)
mw = pi.matrix_world
for f in bm.faces:
    n = (mw.to_3x3() @ f.normal).normalized()
    z = (mw @ f.calc_center_median()).z
    if n.z > 0.9 and z < 0.05:
        f.material_index = len(me.materials) - 2  # mesmo material do vinilico; o solido proprio fica por cima
    elif n.z > 0.9:
        f.material_index = len(me.materials) - 1
    else:
        f.material_index = len(me.materials) - 3
for f in bm.faces:
    if f.material_index == len(me.materials) - 2:
        for v in f.verts:
            v.co.z -= 0.001 / max(pi.matrix_world.to_scale().z, 1e-9)
bm.to_mesh(me); bm.free()


# 4. Materiais
def novo(nome):
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    return m, nt, p


def bevel(nt, p, raio=0.003):
    b = nt.nodes.new("ShaderNodeBevel"); b.inputs["Radius"].default_value = raio
    nt.links.new(b.outputs[0], p.inputs["Normal"])


def textura(nt, arquivo, cs="sRGB", escala=1.0):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, arquivo))
    t.image.colorspace_settings.name = cs; t.projection = "BOX"; t.projection_blend = 0.2
    nt.links.new(mp.outputs[0], t.inputs[0])
    return t


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


TECIDO = re.compile(r"Bonnie|Sofa|estof|Almofada|Cabeceira|Queen|Encosto|Assento|Daiane", re.I)
PEDRA = re.compile(r"Bancada|Pedra|Itaunas|Itaúnas", re.I)
METAL = re.compile(r"inox|Depurador|Lixeira|torneira|Arion|Ducha", re.I)

cache = {}
for o in meshes:
    for i, m in enumerate(o.data.materials):
        if m is None:
            continue
        if o is pi:
            continue
        if o.name.startswith("Vinilico_continuo"):
            o.data.materials[i] = bpy.data.materials["Piso_vinilico"]
            continue
        c, a = cor_alpha(m)
        tipo = ("vidro" if VIDRO.search(o.name) and "Espelho" not in o.name else
                "espelho" if "Espelho" in o.name else
                "tecido" if TECIDO.search(o.name) else
                "pedra" if PEDRA.search(o.name) and abs(c[0] - 0.73) < 0.05 else
                "metal" if METAL.search(o.name) else
                "preto" if lum(c) < 0.03 else "chapa")
        k = (m.name, tipo)
        if k not in cache:
            nm, nt, p = novo(f"{tipo}_{m.name}")
            p.inputs["Base Color"].default_value = c
            if tipo == "vidro":
                p.inputs["Base Color"].default_value = (0.92, 0.96, 0.95, 1)
                p.inputs["Transmission Weight"].default_value = 1.0
                p.inputs["Roughness"].default_value = 0.0
                p.inputs["IOR"].default_value = 1.5
                lp = nt.nodes.new("ShaderNodeLightPath"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
                mx = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes["Material Output"]
                nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); nt.links.new(p.outputs[0], mx.inputs[1])
                nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
            elif tipo == "espelho":
                p.inputs["Base Color"].default_value = (0.9, 0.9, 0.9, 1)
                p.inputs["Metallic"].default_value = 1.0; p.inputs["Roughness"].default_value = 0.02
            elif tipo == "tecido":
                p.inputs["Roughness"].default_value = 0.95
                p.inputs["Sheen Weight"].default_value = 0.6; p.inputs["Sheen Roughness"].default_value = 0.4
                bevel(nt, p, 0.02)
            elif tipo == "pedra":
                nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 220; nz.inputs["Detail"].default_value = 6
                cr = nt.nodes.new("ShaderNodeValToRGB")
                cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (0.25, 0.24, 0.22, 1)
                cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (c[0] * 1.15, c[1] * 1.15, c[2] * 1.15, 1)
                nt.links.new(nz.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs["Base Color"])
                p.inputs["Roughness"].default_value = 0.18
                bevel(nt, p, 0.003)
            elif tipo == "metal":
                p.inputs["Metallic"].default_value = 1.0; p.inputs["Roughness"].default_value = 0.25
                if lum(c) > 0.05:
                    p.inputs["Base Color"].default_value = (0.75, 0.75, 0.74, 1)
            elif tipo == "preto":
                p.inputs["Roughness"].default_value = 0.3
                bevel(nt, p, 0.002)
            else:  # chapa de MDF / pintura de peca: fosco, aresta levemente quebrada
                p.inputs["Roughness"].default_value = 0.55
                p.inputs["Specular IOR Level"].default_value = 0.4
                bevel(nt, p, 0.0015)
            cache[k] = nm
        o.data.materials[i] = cache[k]

# Construcao
m = bpy.data.materials["Parede_AlgodaoEgipcio"]; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.80, 0.76, 0.68, 1)  # tom aproximado de off-white quente; amostra de tinta pendente
p.inputs["Roughness"].default_value = 0.9
m = bpy.data.materials["Topo_parede"]; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.85, 0.85, 1)
m = bpy.data.materials["Piso_vinilico"]; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
d = textura(nt, "laminate_floor_02_diff_2k.jpg", "sRGB", 0.45)
hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.75; hsv.inputs["Value"].default_value = 1.15
nt.links.new(d.outputs[0], hsv.inputs["Color"]); nt.links.new(hsv.outputs[0], p.inputs["Base Color"])
r = textura(nt, "laminate_floor_02_rough_2k.jpg", "Non-Color", 0.45)
mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 0.8
nt.links.new(r.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
nn = textura(nt, "laminate_floor_02_nor_gl_2k.jpg", "Non-Color", 0.45)
nm_ = nt.nodes.new("ShaderNodeNormalMap"); nm_.inputs["Strength"].default_value = 0.5
nt.links.new(nn.outputs[0], nm_.inputs["Color"]); nt.links.new(nm_.outputs[0], p.inputs["Normal"])

# 5. Teto (2,55 m vigente no ESTADO_ATUAL) so para fechar a luz; a laje nao esta no CAD.
amin, amax = bbox(pi)
bpy.ops.mesh.primitive_plane_add(size=1, location=((amin.x + amax.x) / 2, (amin.y + amax.y) / 2, 2.55))
teto = bpy.context.active_object; teto.name = "Teto_ilustrativo"
teto.scale = (amax.x - amin.x, amax.y - amin.y, 1)
mt, nt, p = novo("Teto_branco"); p.inputs["Base Color"].default_value = (0.86, 0.86, 0.85, 1); p.inputs["Roughness"].default_value = 0.9
teto.data.materials.append(mt)

# 6. Ceu e sol. Eixos do modelo: -Y aponta ~243 graus (janela da sala), +X ~153 graus (banheiro).
w = bpy.data.worlds.new("Ceu"); sc.world = w
nt = w.node_tree; bg = nt.nodes["Background"]
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(TEX, "kloofendal_48d_partly_cloudy_puresky_2k.hdr"))
nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.6


def azimute(az_graus):
    t = math.radians(az_graus - 63.0)
    return Vector((math.sin(t), math.cos(t), 0))


SOL_AZ, SOL_EL = 250.0, 14.0  # fim de tarde de dezembro, ilustrativo
dir_sol = azimute(SOL_AZ) * math.cos(math.radians(SOL_EL)) + Vector((0, 0, math.sin(math.radians(SOL_EL))))
sol = bpy.data.lights.new("Sol", "SUN"); sol.energy = 6.0; sol.angle = math.radians(1.0)
sol.color = (1.0, 0.86, 0.70)
so = bpy.data.objects.new("Sol", sol); sc.collection.objects.link(so)
so.rotation_euler = (-dir_sol).to_track_quat("-Z", "Y").to_euler()

# Fita COB 3000 K atras do painel da TV (luz decorativa da sala).
fita = bpy.data.lights.new("Fita_TV_3000K", "AREA"); fita.shape = "RECTANGLE"; fita.size = 1.0; fita.size_y = 0.02
fita.energy = 25; fita.color = (1.0, 0.80, 0.58)
fo = bpy.data.objects.new("Fita_TV_3000K", fita); sc.collection.objects.link(fo)
fo.location = (2.40, 2.45, 1.60)  # sob a prateleira alta, lavando o painel para baixo

# 7. Cameras de teste
CAMS = {
    "01_jantar_para_janela": ((2.30, 5.35, 1.40), (0.55, 2.10, 0.85), 16),
    "02_janela_para_jantar": ((1.75, 2.00, 1.45), (0.80, 4.90, 0.80), 16),
    "03_sofa_para_tv": ((0.30, 3.35, 1.15), (2.35, 2.40, 1.00), 20),
}
for nome, (pos, alvo, mm) in CAMS.items():
    cd = bpy.data.cameras.new(nome); cd.lens = mm; cd.sensor_width = 36; cd.clip_start = 0.05
    co = bpy.data.objects.new(nome, cd); sc.collection.objects.link(co)
    co.location = pos; co.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

# 8. Render
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices:
    dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples = 64 if MODO == "preview" else 512
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if MODO == "preview" else (1920, 1080)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 1.0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Sala_R55.blend"))
for nome in CAMS:
    sc.camera = bpy.data.objects[nome]
    sc.render.filepath = os.path.join(OUT, f"{nome}_{MODO}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", nome)
