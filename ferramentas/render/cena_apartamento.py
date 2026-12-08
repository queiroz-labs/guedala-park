# MEDIDAS: nao se aplica - aparencia sobre a geometria R55 exportada; deslocamentos so do ensaio documentado de 7 cm (Ajustes_integrados.md)
"""Monta a cena realista do apartamento (sala e cozinha) no Blender a partir do GLB do CAD vigente e renderiza vistas.

Uso: blender -b -P cena_apartamento.py -- <glb> <ferramentas_locais> <pasta_saida> [preview|final] [cameras,separadas]
<ferramentas_locais> contem texturas/ e modelos/ (Poly Haven, CC0).

Tudo que nao vem do CAD e ilustrativo e esta marcado como tal no README desta pasta:
decoracao, espessura visual do tampo Berlin, tapete, cortina, travessa da janela, sol e vista.
"""
import bpy, bmesh, math, sys, re, os, glob
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, LOCAIS, OUT = argv[0], argv[1], argv[2]
MODO = argv[3] if len(argv) > 3 else "preview"
SO_CAMS = argv[4].split(",") if len(argv) > 4 else None
TEX, MOD = os.path.join(LOCAIS, "texturas"), os.path.join(LOCAIS, "modelos")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene


def malhas():
    return [o for o in sc.objects if o.type == "MESH"]


def bbox(o):
    ps = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in ps) for i in range(3)]), Vector([max(p[i] for p in ps) for i in range(3)])


def obj(prefixo):
    return next(o for o in malhas() if o.name.startswith(prefixo))


# ---------------------------------------------------------------- 1. limpeza
vistos = {}
for o in malhas():
    a, b = bbox(o)
    chave = (re.sub(r"\.\d{3}$", "", o.name), tuple(round(v, 4) for v in (*a, *b)), len(o.data.vertices))
    if chave in vistos:
        bpy.data.objects.remove(o)
    else:
        vistos[chave] = o

# Cadeiras Lina sao "gabarito Lina" no CAD e ficam; demais gabaritos/marcadores/reservas saem do video.
OCULTAR = re.compile(r"Minifix|marcador|Trava T51|Reserva hidr|Vazio útil|Corpo carregado|reserva371|"
                     r"Freio superior|Faixa de suporte|Contenção removível|Sapata - projecao|Cozinha_Escorredor|Queen_futura", re.I)  # escorredor guardado no gabinete (Elias, 04/12/2026)
VIDRO = re.compile(r"Folha_Vidro|vidro|Box_transparente|Espelho", re.I)


def cor_alpha(m):
    n = m.node_tree.nodes.get("Principled BSDF")
    return tuple(n.inputs["Base Color"].default_value), n.inputs["Alpha"].default_value


for o in malhas():
    lina = "gabarito Lina" in o.name
    gab = "gabarito" in o.name and not lina
    transp = any(m and cor_alpha(m)[1] < 0.6 for m in o.data.materials)
    if OCULTAR.search(o.name) or gab or (transp and not VIDRO.search(o.name) and not lina):
        bpy.data.objects.remove(o)

# Ensaio de 7 cm (03_Ambientes/Sala_e_jantar/Ajustes_integrados.md): sofa avanca 7 cm em direcao ao banco
# para a cortina caber junto a parede da janela. Cenario condicionado, nao altera o CAD.
SOFA_DY = 0.07
for o in malhas():
    if o.name.startswith("Sala_Sofa_Bonnie"):
        o.matrix_world = Matrix.Translation((0, SOFA_DY, 0)) @ o.matrix_world  # deslocamento no mundo

# ---------------------------------------------------------------- 2. corte da construcao
pi = obj("PI - corte")
me = pi.data
for nome in ("Parede", "PisoCorte", "Topo_parede"):
    me.materials.append(bpy.data.materials.new(nome))
iP, iF, iT = len(me.materials) - 3, len(me.materials) - 2, len(me.materials) - 1
bm = bmesh.new(); bm.from_mesh(me)
mw = pi.matrix_world
for f in bm.faces:
    n = (mw.to_3x3() @ f.normal).normalized()
    z = (mw @ f.calc_center_median()).z
    f.material_index = iF if (n.z > 0.9 and z < 0.05) else iT if n.z > 0.9 else iP
bm.to_mesh(me); bm.free()


# ---------------------------------------------------------------- 3. materiais
def novo(nome):
    m = bpy.data.materials.new(nome)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    return m, nt, p


def bevel_shader(nt, p, raio):
    b = nt.nodes.new("ShaderNodeBevel"); b.inputs["Radius"].default_value = raio
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    return b


def textura(nt, arquivo, cs="sRGB", escala=1.0):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, arquivo), check_existing=True)
    t.image.colorspace_settings.name = cs; t.projection = "BOX"; t.projection_blend = 0.3
    nt.links.new(mp.outputs[0], t.inputs[0])
    return t


def tecido_tex(nome, cor, base, escala, sheen=0.6, normal=0.6, translucido=0.0):
    """Tecido com textura Poly Haven: variacao de luminancia da foto sobre a cor do projeto."""
    m, nt, p = novo(nome)
    d = textura(nt, f"{base}_diff_2k.jpg", "sRGB", escala)
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(d.outputs[0], bw.inputs[0])
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 1.7
    nt.links.new(bw.outputs[0], k.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["A"].default_value = cor
    nt.links.new(k.outputs[0], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    r = textura(nt, f"{base}_rough_2k.jpg", "Non-Color", escala); nt.links.new(r.outputs[0], p.inputs["Roughness"])
    nn = textura(nt, f"{base}_nor_gl_2k.jpg", "Non-Color", escala)
    nm_ = nt.nodes.new("ShaderNodeNormalMap"); nm_.inputs["Strength"].default_value = normal
    nt.links.new(nn.outputs[0], nm_.inputs["Color"]); nt.links.new(nm_.outputs[0], p.inputs["Normal"])
    p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = 0.4
    if translucido:
        p.inputs["Transmission Weight"].default_value = translucido
    return m


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


TECIDO = re.compile(r"estof|Almofada|Cabeceira|Queen|Encosto|Assento|Daiane", re.I)
PEDRA = re.compile(r"^(?!Escritorio).*(Bancada|Pedra|Itaunas|Itaúnas)", re.I)  # bancada do escritorio e Arenza
METAL = re.compile(r"inox|Depurador|Lixeira|torneira|Arion|Ducha", re.I)

def boucle_proc(nome, cor):
    """Boucle: base lisa com laçadas miudas (voronoi) em relevo; sem estampa."""
    m, nt, p = novo(nome)
    p.inputs["Base Color"].default_value = cor
    p.inputs["Roughness"].default_value = 1.0
    p.inputs["Sheen Weight"].default_value = 1.0; p.inputs["Sheen Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260; vo.feature = "SMOOTH_F1"
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(vo.outputs["Distance"], ad.inputs[0]); nt.links.new(nz.outputs["Fac"], ad.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(ad.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], p.inputs["Normal"])
    # leve variacao de tom entre lacadas
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.blend_type = "MULTIPLY"
    cr.inputs["A"].default_value = cor; cr.inputs["B"].default_value = (0.82, 0.80, 0.78, 1)
    nt.links.new(vo.outputs["Distance"], cr.inputs["Factor"]); nt.links.new(cr.outputs["Result"], p.inputs["Base Color"])
    return m


boucle = boucle_proc("Bonnie_boucle", (0.66, 0.60, 0.50, 1))

cache = {}
for o in malhas():
    for i, m in enumerate(o.data.materials):
        if m is None or o is pi:
            continue
        if o.name.startswith("Vinilico_continuo"):
            continue
        if o.name.startswith("Sala_Sofa_Bonnie"):
            o.data.materials[i] = boucle
            continue
        c, a = cor_alpha(m)
        tipo = ("vidro" if VIDRO.search(o.name) and "Espelho" not in o.name else
                "espelho" if "Espelho" in o.name else
                "aluminio" if o.name.startswith("Caixilho") else
                "tela" if o.name.startswith("Sala_TV_") else
                "tecido" if (TECIDO.search(o.name) and not re.search(r"porta|apoio|segundo|corpo", o.name)) or "gabarito Lina" in o.name and lum(c) > 0.3 else
                "pedra" if PEDRA.search(o.name) and abs(c[0] - 0.73) < 0.05 else
                "metal" if METAL.search(o.name) and "porta" not in o.name else
                "preto" if lum(c) < 0.03 else "chapa")
        k = (m.name, tipo)
        if k not in cache:
            nm, nt, p = novo(f"{tipo}_{m.name}")
            p.inputs["Base Color"].default_value = c
            if tipo == "vidro":
                p.inputs["Base Color"].default_value = (0.93, 0.96, 0.95, 1)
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
            elif tipo == "aluminio":  # pintura eletrostatica clara (cor do produto pendente)
                p.inputs["Base Color"].default_value = (0.82, 0.82, 0.80, 1)
                p.inputs["Roughness"].default_value = 0.3; p.inputs["Metallic"].default_value = 0.2
                bevel_shader(nt, p, 0.002)
            elif tipo == "tela":
                p.inputs["Base Color"].default_value = (0.005, 0.006, 0.007, 1)
                p.inputs["Roughness"].default_value = 0.06; p.inputs["Coat Weight"].default_value = 0.5
            elif tipo == "tecido":
                p.inputs["Roughness"].default_value = 0.95
                p.inputs["Sheen Weight"].default_value = 0.6; p.inputs["Sheen Roughness"].default_value = 0.4
                nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
                nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], p.inputs["Normal"])
            elif tipo == "pedra":  # Branco Itaunas: fundo claro quente, graos cinza, bege e poucos pretos
                vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 240
                nzv = nt.nodes.new("ShaderNodeTexNoise"); nzv.inputs["Scale"].default_value = 30; nzv.inputs["Detail"].default_value = 4
                tcp = nt.nodes.new("ShaderNodeTexCoord"); mixv = nt.nodes.new("ShaderNodeMix"); mixv.data_type = "VECTOR"
                mixv.inputs["Factor"].default_value = 0.04
                nt.links.new(tcp.outputs["Object"], mixv.inputs["A"]); nt.links.new(nzv.outputs["Color"], mixv.inputs["B"])
                nt.links.new(mixv.outputs["Result"], vo.inputs["Vector"])
                bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(vo.outputs["Color"], bw.inputs[0])
                cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; els = cr.color_ramp.elements
                els[0].position = 0.0; els[0].color = (0.10, 0.10, 0.10, 1)
                els[1].position = 0.04; els[1].color = (0.50, 0.49, 0.47, 1)
                for pos_, cor_ in ((0.16, (0.70, 0.64, 0.55, 1)), (0.30, (0.80, 0.78, 0.74, 1)), (0.75, (0.86, 0.85, 0.82, 1))):
                    e_ = els.new(pos_); e_.color = cor_
                nt.links.new(bw.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], p.inputs["Base Color"])
                p.inputs["Roughness"].default_value = 0.16
                bevel_shader(nt, p, 0.003)
            elif tipo == "metal":
                p.inputs["Metallic"].default_value = 1.0; p.inputs["Roughness"].default_value = 0.25
                if lum(c) > 0.05:
                    p.inputs["Base Color"].default_value = (0.75, 0.75, 0.74, 1)
            elif tipo == "preto":
                p.inputs["Roughness"].default_value = 0.35
            else:  # MDF / pintura de peca: fosco, leve variacao para nao parecer plastico
                p.inputs["Roughness"].default_value = 0.5
                p.inputs["Specular IOR Level"].default_value = 0.4
                nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 400
                rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.42; rr.inputs["To Max"].default_value = 0.58
                nt.links.new(nz.outputs[0], rr.inputs[0]); nt.links.new(rr.outputs[0], p.inputs["Roughness"])
            cache[k] = nm
        o.data.materials[i] = cache[k]

# Construcao
p = bpy.data.materials["Parede"].node_tree.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.80, 0.76, 0.68, 1)  # off-white quente aproximado (Algodao Egipcio; amostra pendente)
p.inputs["Roughness"].default_value = 0.92
ntp = bpy.data.materials["Parede"].node_tree  # textura leve de rolo de pintura
nzp = ntp.nodes.new("ShaderNodeTexNoise"); nzp.inputs["Scale"].default_value = 350; nzp.inputs["Detail"].default_value = 8
bpp = ntp.nodes.new("ShaderNodeBump"); bpp.inputs["Strength"].default_value = 0.04
ntp.links.new(nzp.outputs[0], bpp.inputs["Height"]); ntp.links.new(bpp.outputs[0], p.inputs["Normal"])
bpy.data.materials["Topo_parede"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.85, 0.85, 1)

piso, nt, p = novo("Piso_vinilico")
d = textura(nt, "laminate_floor_02_diff_2k.jpg", "sRGB", 0.45)
hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.75; hsv.inputs["Value"].default_value = 1.15
nt.links.new(d.outputs[0], hsv.inputs["Color"]); nt.links.new(hsv.outputs[0], p.inputs["Base Color"])
r = textura(nt, "laminate_floor_02_rough_2k.jpg", "Non-Color", 0.45)
mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = 0.8
nt.links.new(r.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
nn = textura(nt, "laminate_floor_02_nor_gl_2k.jpg", "Non-Color", 0.45)
nm_ = nt.nodes.new("ShaderNodeNormalMap"); nm_.inputs["Strength"].default_value = 0.5
nt.links.new(nn.outputs[0], nm_.inputs["Color"]); nt.links.new(nm_.outputs[0], p.inputs["Normal"])
for o in malhas():
    if o.name.startswith("Vinilico_continuo"):
        o.data.materials.clear(); o.data.materials.append(piso)
me.materials[iF] = piso
# piso do corte fica 1 mm abaixo do vinilico (evita disputa de superficie)
bm = bmesh.new(); bm.from_mesh(me)
vs = {v for f in bm.faces if f.material_index == iF for v in f.verts}
for v in vs:
    v.co.z -= 0.001 / max(pi.matrix_world.to_scale().z, 1e-9)
bm.to_mesh(me); bm.free()


# ---------------------------------------------------------------- 4. arestas e estofados
def soldar(o):
    """O GLB do FreeCAD traz cada face solta; sem soldar, o bevel nao arredonda as arestas."""
    if o.data.users > 1:
        o.data = o.data.copy()
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-5)
    bm_.to_mesh(o.data); bm_.free()


def mod_bevel(o, largura, seg=3):
    b = o.modifiers.new("Bevel", "BEVEL"); b.width = largura; b.segments = seg
    b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    return b


def macio(o, largura, rugas=0.003):
    """Estofado: aresta arredondada + subdivisao + leve irregularidade."""
    soldar(o)
    b = mod_bevel(o, largura, 8); b.harden_normals = True; b.profile = 0.6
    if rugas and False:
        tx = bpy.data.textures.get("rugas") or bpy.data.textures.new("rugas", "CLOUDS")
        tx.noise_scale = 0.12
        dp = o.modifiers.new("Rugas", "DISPLACE"); dp.texture = tx; dp.strength = rugas; dp.mid_level = 0.5
        dp.texture_coords = "GLOBAL"
    for pg in o.data.polygons:
        pg.use_smooth = True


ESTOFADO = {"077": 0.02, "078": 0.0, "079": 0.045, "080": 0.045, "081": 0.05, "082": 0.04, "083": 0.04}
for o in malhas():
    if o.name.startswith("Sala_Sofa_Bonnie"):
        k = re.search(r"_(\d{3})$", re.sub(r"\.\d{3}$", "", o.name)).group(1)
        if ESTOFADO.get(k):
            macio(o, ESTOFADO[k], 0.004 if k in ("079", "080", "081") else 0.002)
    elif re.match(r"Almofada \d", o.name) or o.name.startswith("Sala_Encosto_do_banco"):
        macio(o, 0.018, 0.002)

# Tampo Berlin: no CAD e um plano (espessura desconhecida). Espessura visual de 25 mm para baixo, ilustrativa.
tampo = obj("Berlin - superficie superior")
sol_ = tampo.modifiers.new("EspessuraVisual", "SOLIDIFY"); sol_.thickness = 0.025
sol_.offset = -1.0 if (tampo.matrix_world.to_3x3() @ tampo.data.polygons[0].normal).z > 0 else 1.0
mod_bevel(tampo, 0.004, 3)

# Demais pecas do CAD (caixas simples): aresta quebrada de 1,5-2,5 mm.
for o in malhas():
    if o is pi or o.name.startswith(("Vinilico", "Sala_Sofa_Bonnie", "Berlin - superficie")) or o.modifiers:
        continue
    if len(o.data.vertices) <= 600:
        soldar(o)
        a, b = bbox(o)
        dmin = min(b - a)
        if dmin > 0.006:
            bv = mod_bevel(o, min(0.004 if "gabarito Lina" in o.name else 0.0025, dmin * 0.2), 3)
            bv.harden_normals = True
            for pg in o.data.polygons:
                pg.use_smooth = True

# Pecas curvas do CAD (muitos vertices: cadeiras, louca, metais, eletros): soldar e sombrear liso ate 35 graus,
# mantendo vivas as arestas mais fechadas. Sem isso cada triangulo aparece como faceta ("efeito Minecraft").
for o in malhas():
    if o is pi or o.name.startswith("Vinilico") or o.modifiers or len(o.data.vertices) <= 600:
        continue
    soldar(o)
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(35))

# Azul Petroleo dos aereos da cozinha: tom do projeto #294b51 (paleta R15 do site, material "petrol"; o mesmo do CAD).
# Elias, 06/12/2026: "acerte o tom definido no projeto". Sob a luz 3000 K a cor do CAD saia verde-turquesa; a cor
# base abaixo foi calibrada no Blender para o render sair ~sRGB 55/98/106 (matiz de #294b51), fosco Matt.
PETROLEO = (0.0043, 0.0254, 0.0449, 1.0)
for m in bpy.data.materials:
    pb = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
    if pb and not pb.inputs["Base Color"].is_linked:
        c = pb.inputs["Base Color"].default_value
        if abs(c[0] - 0.022) < 0.004 and abs(c[1] - 0.070) < 0.004 and abs(c[2] - 0.082) < 0.004:
            pb.inputs["Base Color"].default_value = PETROLEO; pb.inputs["Roughness"].default_value = 0.85
            pb.inputs["Specular IOR Level"].default_value = 0.08
            print("PETROLEO", m.name)

# ---------------------------------------------------------------- 4b. polimento das pecas "caixote" do CAD
# No CAD, cadeira, sofa-cama, torneiras e mangueiras sao caixas de referencia. No video ficam arredondadas, no
# mesmo volume e posicao (ilustrativo; o CAD nao muda).
def arredondar(o, teto, frac=0.42):
    a, b = bbox(o)
    o.modifiers.clear()
    macio(o, max(0.001, min(teto, frac * min(b - a))))


for o in malhas():
    n = o.name
    if n.startswith("Escritorio_Sofa_cama_Daiane"):
        arredondar(o, 0.012 if n.endswith("_122") else 0.035)  # base, assentos, bracos e encosto estofados
    elif n.startswith("Cadeira escritório") and len(o.data.vertices) <= 8:
        arredondar(o, 0.045 if re.search(r"Assento|Encosto|ApoioCabeca", n) else 0.012)
    elif re.match(r"(Cozinha|Lavanderia)_Lixeira", n) and len(o.data.vertices) <= 8:
        arredondar(o, 0.03, 0.2)


def tubo(nome, pontos, raio, mat):
    """Tubo liso (Bezier com alcas automaticas) passando pelos pontos."""
    cu = bpy.data.curves.new(nome, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = raio; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pontos) - 1)
    for bp, p in zip(sp.bezier_points, pontos):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(nome, cu); sc.collection.objects.link(ob)
    cu.materials.append(mat)
    for s in cu.splines:
        s.use_smooth = True
    return ob


def centro(o):
    a, b = bbox(o)
    return (a + b) / 2


def esconder(o):
    o.hide_render = True; o.hide_viewport = True


preto_mang, _, pm_ = novo("Mangueira_preta_fosca")
pm_.inputs["Base Color"].default_value = (0.02, 0.02, 0.022, 1); pm_.inputs["Roughness"].default_value = 0.45
pm_.inputs["Metallic"].default_value = 0.3
# Mangueiras (ducha higienica e chuveiro do box): no CAD sao tracos soltos; viram um tubo continuo pelos centros.
for prefixo, de, ate, raio in (("Banho_Ducha_higienica_preta_quente_e_fria", 1, 14, 0.0055),
                               ("Banho_Box_transparente_Addra_Livo_Black_Matte", 9, 24, 0.0055)):
    tracos = sorted((o for o in malhas() if re.match(re.escape(prefixo) + r"(\d{3})_\d+$", o.name)
                     and de <= int(re.match(re.escape(prefixo) + r"(\d{3})", o.name).group(1)) <= ate),
                    key=lambda o: int(re.match(re.escape(prefixo) + r"(\d{3})", o.name).group(1)))
    if len(tracos) > 2:
        tubo("Mangueira_" + prefixo[:12], [centro(o) for o in tracos], raio, preto_mang)
        for o in tracos:
            esconder(o)

# Torneiras: haste e bica retangulares viram tubo redondo com curva suave, no mesmo contorno do CAD.
for haste_n, bica_n, raio in (("Cozinha_Cuba_Dora_torneira_Apurema001", "Cozinha_Cuba_Dora_torneira_Apurema002", 0.011),
                              ("Banho_Addra_Arion_Black_bica_alta_", "Banho_Addra_Arion_Black_bica_alta001", 0.016)):
    haste, bica = obj(haste_n), obj(bica_n)
    ha, hb = bbox(haste); ba, bb_ = bbox(bica)
    x = (ha.x + hb.x) / 2; yh = (ha.y + hb.y) / 2; zt = (ba.z + bb_.z) / 2
    yb = ba.y if abs(ba.y - yh) > abs(bb_.y - yh) else bb_.y  # ponta da bica
    s = 1 if yb > yh else -1
    pts = [Vector((x, yh, ha.z)), Vector((x, yh, zt - 3 * raio)), Vector((x, yh + s * 1.2 * raio, zt - 0.6 * raio)),
           Vector((x, yh + s * 3.5 * raio, zt)), Vector((x, yb - s * raio, zt))]
    tubo("Torneira_" + haste_n[:10], pts, raio, haste.data.materials[0])
    esconder(haste); esconder(bica)

# ---------------------------------------------------------------- 5. teto, janela, cortina, tapete
amin, amax = bbox(pi)
bpy.ops.mesh.primitive_plane_add(size=1, location=((amin.x + amax.x) / 2, (amin.y + amax.y) / 2, 2.55))
teto = bpy.context.active_object; teto.name = "Teto_ilustrativo"
teto.scale = (amax.x - amin.x, amax.y - amin.y, 1)
mt, nt, p = novo("Teto_branco"); p.inputs["Base Color"].default_value = (0.86, 0.86, 0.85, 1); p.inputs["Roughness"].default_value = 0.92
teto.data.materials.append(mt)


def caixa(nome, x0, y0, z0, x1, y1, z1, mat, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = nome; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if bev:
        mod_bevel(o, bev, 3)
    return o


jan = obj("Caixilho_Sala"); ja, jb = bbox(jan)
alu = next(m for m in bpy.data.materials if m.name.startswith("aluminio_"))
# Travessa central de janela de correr: ilustrativa (perfil real da esquadria nao especificado).
xm = (ja.x + jb.x) / 2
caixa("Janela_travessa_ilustrativa", xm - 0.02, ja.y + 0.03, ja.z + 0.02, xm + 0.02, jb.y - 0.03, jb.z - 0.02, alu, 0.003)

# Cortina C2 Areia (aspecto linho), aberta e recolhida para o lado do sofa, na faixa de 7 cm do ensaio.
Y_PAREDE = 1.85
trilho_m, _, tp = novo("Trilho_branco"); tp.inputs["Base Color"].default_value = (0.85, 0.85, 0.84, 1); tp.inputs["Roughness"].default_value = 0.4
caixa("Trilho_cortina_ilustrativo", 0.0, Y_PAREDE + 0.012, 2.525, jb.x + 0.30, Y_PAREDE + 0.032, 2.55, trilho_m, 0.002)
linho = tecido_tex("Cortina_C2_areia", (0.80, 0.70, 0.56, 1), "rough_linen", 3.0, sheen=0.4, normal=0.5, translucido=0.25)
bm = bmesh.new()
LARG, ALT, NX, NZ = 0.58, 2.50, 120, 50
onda, amp = 0.075, 0.018
grid = []
for iz in range(NZ + 1):
    z = 0.015 + ALT * iz / NZ
    linha = []
    for ix in range(NX + 1):
        x = 0.01 + LARG * ix / NX
        y = Y_PAREDE + 0.035 + amp * math.sin(2 * math.pi * x / onda) * (0.85 + 0.15 * math.sin(z * 3.1 + x * 7))
        linha.append(bm.verts.new((x, y, z)))
    grid.append(linha)
for iz in range(NZ):
    for ix in range(NX):
        bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
mc = bpy.data.meshes.new("Cortina"); bm.to_mesh(mc); bm.free()
cort = bpy.data.objects.new("Cortina_C2_ilustrativa", mc); sc.collection.objects.link(cort)
cort.data.materials.append(linho)
sd = cort.modifiers.new("Esp", "SOLIDIFY"); sd.thickness = 0.0012
for pg in mc.polygons:
    pg.use_smooth = True

# Tapete Almeidas 140x200 off-white, pelo baixo (escolha de 20/09/2026); implantacao ilustrativa, encaixe pendente.
tap_m = tecido_tex("Tapete_offwhite", (0.66, 0.61, 0.52, 1), "polar_fleece", 4.0, sheen=0.9, normal=1.4)
caixa("Tapete_ilustrativo", 0.75, 1.88, 0.0, 2.15, 3.88, 0.008, tap_m, 0.003)


# ---------------------------------------------------------------- 6. decoracao ilustrativa (Poly Haven, CC0)
def importar(nome, filtro=None):
    antes = set(sc.objects)
    g = glob.glob(os.path.join(MOD, nome, "*.gltf"))
    if g:
        bpy.ops.import_scene.gltf(filepath=g[0])
    else:
        with bpy.data.libraries.load(glob.glob(os.path.join(MOD, nome, "*.blend"))[0]) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o and o.type == "MESH":
                sc.collection.objects.link(o)
        bpy.context.view_layer.update()  # sem isto matrix_world fica identidade e as pecas empilham na origem
    novos = [o for o in sc.objects if o not in antes]
    for o in novos:
        if o.type == "MESH" and filtro and not re.search(filtro, o.name):
            bpy.data.objects.remove(o)
    novos = [o for o in sc.objects if o not in antes and o.type in ("MESH", "EMPTY")]
    raiz = bpy.data.objects.new(f"DECOR_{nome}", None); sc.collection.objects.link(raiz)
    ms = [o for o in novos if o.type == "MESH"]
    ps = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    cx = sum(p.x for p in ps) / len(ps); cy = sum(p.y for p in ps) / len(ps); z0 = min(p.z for p in ps)
    for o in novos:
        if o.parent is None:
            mwo = o.matrix_world.copy()
            o.parent = raiz
            o.matrix_world = mwo
    for o in novos:
        if o.parent is raiz:
            o.location -= Vector((cx, cy, z0))
    return raiz


def por(nome, local, rot_z=0.0, filtro=None, escala=1.0):
    r = importar(nome, filtro)
    r.location = local; r.rotation_euler = (0, 0, math.radians(rot_z)); r.scale = (escala,) * 3
    return r


# O conjunto de livros e uma fileira de 2,5 m com 87 volumes; so os 7 primeiros (0,24 m) cabem na prateleira.
# Sem o catalogo de 32 cm (cover03): na sala atravessava a fileira de livros; no escritorio, deitado no sentido
# da profundidade (35 cm), passava 5 cm da borda e parecia flutuar.
LIVROS = r"^book_.*cover0[1-7](\.\d{3})?$"
sofa_assento_z = 0.51
alm1 = tecido_tex("Almofada_linho_offwhite", (0.80, 0.76, 0.68, 1), "rough_linen", 4.0, sheen=0.6)
alm2 = tecido_tex("Almofada_linho_terracota", (0.45, 0.20, 0.11, 1), "rough_linen", 4.0, sheen=0.6)
for filtro, y, mat in ((r"pillow01", 2.45, alm1), (r"pillow02", 3.10, alm2)):
    r_ = por("throw_pillows_01", (0.36, y + SOFA_DY, sofa_assento_z), 90, filtro)
    for o in r_.children_recursive:
        if o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(mat)
manta_m = tecido_tex("Manta_caramelo", (0.80, 0.46, 0.20, 1), "knitted_fleece", 5.0, sheen=0.7, normal=1.2)
# Manta: simulacao de tecido caindo sobre o assento e a frente do sofa (forma natural, ilustrativa).
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=32, size=1, location=(0.70, 3.28 + SOFA_DY, 0.70))
manta = bpy.context.active_object; manta.name = "Manta_ilustrativa"
manta.scale = (0.90, 0.40, 1); manta.rotation_euler = (0, 0, math.radians(6))
bpy.ops.object.transform_apply(scale=True, rotation=True)
manta.data.materials.append(manta_m)
# Colisores proprios (caixas no mundo, fora do render): as malhas do GLB vem com escala herdada.
colisores = []
for o in [o for o in malhas() if o.name.startswith("Sala_Sofa_Bonnie")]:
    a, b = bbox(o)
    cx = caixa("COL_" + o.name, a.x, a.y, a.z, b.x, b.y, b.z, boucle)
    cx.hide_render = True
    cx.modifiers.new("Col", "COLLISION"); cx.collision.thickness_outer = 0.004; cx.collision.cloth_friction = 10
    colisores.append(cx)
chao = caixa("COL_piso", 0.0, 1.85, -0.05, 2.45, 5.6, 0.0, boucle); chao.hide_render = True
chao.modifiers.new("Col", "COLLISION"); chao.collision.cloth_friction = 10; colisores.append(chao)
cl_ = manta.modifiers.new("Cloth", "CLOTH"); cs = cl_.settings
cs.quality = 8; cs.mass = 0.35; cs.tension_stiffness = 8; cs.compression_stiffness = 8; cs.bending_stiffness = 0.8
cl_.collision_settings.distance_min = 0.004; cl_.collision_settings.friction = 80; cs.air_damping = 5; cl_.collision_settings.use_self_collision = False
cl_.point_cache.frame_start = 1; cl_.point_cache.frame_end = 45
for f in range(1, 46):
    sc.frame_set(f)
bpy.context.view_layer.objects.active = manta
for o in sc.objects:
    o.select_set(o is manta)
bpy.ops.object.modifier_apply(modifier="Cloth")
for o in colisores:
    bpy.data.objects.remove(o)
sc.frame_set(1)
manta.modifiers.new("Esp", "SOLIDIFY").thickness = 0.009
manta.modifiers.new("Sub", "SUBSURF").render_levels = 1
for pg in manta.data.polygons:
    pg.use_smooth = True
por("potted_plant_04", (2.31, 2.40, 1.65), 20)  # suculenta pequena na prateleira alta (Elias, 04/12/2026: "bem pequeno")
por("ceramic_vase_03", (2.31, 2.08, 1.65))
por("decorative_book_set_01", (2.31, 2.72, 1.65), 0, LIVROS)
por("standing_picture_frame_01", (2.30, 2.86, 0.35), 180)  # frente para a sala
# Suportes ilustrativos: TV e soundbar ficam afastadas do painel no CAD; bracos de aco grafite ate o painel.
aco, _, pac = novo("Aco_grafite_suporte"); pac.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1)
pac.inputs["Metallic"].default_value = 0.8; pac.inputs["Roughness"].default_value = 0.4
painel_x = bbox(obj("Sala_Painel_liso_da_TV"))[0].x
for nome_, gap in (("Sala_TV_50", 0.0), ("Sala_Soundbar_futura", 0.0)):
    ta, tb = bbox(obj(nome_))
    zc, alt = ((ta.z + tb.z) / 2, 0.30) if "TV" in nome_ else (ta.z + 0.02, 0.04)
    for yy in (ta.y + 0.30 * (tb.y - ta.y), ta.y + 0.70 * (tb.y - ta.y)):
        caixa("Suporte_parede", tb.x - 0.005, yy - 0.015, zc - alt / 2, painel_x, yy + 0.015, zc + alt / 2, aco, 0.002)
    if "TV" in nome_:  # placa VESA de ligacao entre os bracos
        caixa("Suporte_parede", painel_x - 0.012, ta.y + 0.28 * (tb.y - ta.y), zc - 0.02, painel_x, ta.y + 0.72 * (tb.y - ta.y), zc + 0.02, aco, 0.002)
# Quadro ilustrativo 60x80: moldura preta fina, passe-partout e gravura abstrata em tons terrosos.
yq, zq = 2.82 + SOFA_DY / 2, 1.55
mold, _, mp_ = novo("Moldura_preta"); mp_.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1); mp_.inputs["Roughness"].default_value = 0.4
caixa("Quadro_moldura", 0.0, yq - 0.30, zq - 0.40, 0.025, yq + 0.30, zq + 0.40, mold, 0.002)
pp, _, pp_ = novo("Passepartout"); pp_.inputs["Base Color"].default_value = (0.83, 0.81, 0.76, 1); pp_.inputs["Roughness"].default_value = 0.9
caixa("Quadro_passepartout", 0.0, yq - 0.28, zq - 0.38, 0.027, yq + 0.28, zq + 0.38, pp)
arte, nt_a, pa = novo("Gravura_abstrata"); pa.inputs["Roughness"].default_value = 0.8
wv = nt_a.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.2; wv.inputs["Distortion"].default_value = 6
wv.inputs["Detail"].default_value = 3; wv.wave_profile = "SIN"
cr_ = nt_a.nodes.new("ShaderNodeValToRGB"); el = cr_.color_ramp.elements
el[0].position = 0.25; el[0].color = (0.42, 0.20, 0.10, 1); el[1].position = 0.75; el[1].color = (0.78, 0.70, 0.58, 1)
e2 = el.new(0.5); e2.color = (0.20, 0.26, 0.22, 1)
nt_a.links.new(wv.outputs["Fac"], cr_.inputs[0]); nt_a.links.new(cr_.outputs[0], pa.inputs["Base Color"])
caixa("Quadro_gravura", 0.0, yq - 0.20, zq - 0.28, 0.028, yq + 0.20, zq + 0.28, arte)
tampo_a, tampo_b = bbox(tampo)
cx_, cy_ = (tampo_a.x + tampo_b.x) / 2, (tampo_a.y + tampo_b.y) / 2
por("wooden_bowl_01", (cx_, cy_, tampo_b.z))
for i, (dx, dy) in enumerate([(-0.04, -0.02), (0.045, 0.0), (0.0, 0.045)]):
    por("food_apple_01", (cx_ + dx, cy_ + dy, tampo_b.z + 0.02 + 0.02 * (i == 2)), 40 * i)

# ---------------------------------------------------------------- 6b. cozinha
def prisma_arredondado(nome, cx, cy, lx, ly, z0, z1, raio, raio_fundo=0.0, aberto=False):
    """Caixa com cantos verticais de raio dado; aberta em cima vira cuba."""
    bm_ = bmesh.new()
    bmesh.ops.create_cube(bm_, size=1.0)
    for v in bm_.verts:
        v.co = Vector((cx + v.co.x * lx, cy + v.co.y * ly, z0 + (v.co.z + 0.5) * (z1 - z0)))
    verticais = [e for e in bm_.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
    bmesh.ops.bevel(bm_, geom=verticais, offset=raio, segments=10, profile=0.5, affect="EDGES")
    if raio_fundo:
        fundo = [e for e in bm_.edges if all(abs(v.co.z - z0) < 1e-6 for v in e.verts)]
        bmesh.ops.bevel(bm_, geom=fundo, offset=raio_fundo, segments=5, profile=0.5, affect="EDGES")
    if aberto:
        topo = [f for f in bm_.faces if all(abs(v.co.z - z1) < 1e-6 for v in f.verts)]
        bmesh.ops.delete(bm_, geom=topo, context="FACES")
    me_ = bpy.data.meshes.new(nome); bm_.to_mesh(me_); bm_.free()
    o_ = bpy.data.objects.new(nome, me_); sc.collection.objects.link(o_)
    for pg in me_.polygons:
        pg.use_smooth = True
    return o_


inox, _, pin = novo("Inox_escovado")
pin.inputs["Base Color"].default_value = (0.80, 0.80, 0.79, 1); pin.inputs["Metallic"].default_value = 1.0
pin.inputs["Roughness"].default_value = 0.28; pin.inputs["Anisotropic"].default_value = 0.6

# Cuba Dora 40 BL R6, instalacao por baixo da pedra: 40 x 34 cm, 18,5 cm de fundo, raio interno 60 mm
# (ficha Tramontina citada em 03_Ambientes/Cozinha/Cuba_torneira_e_tabua.md). Centro = caixa da cuba no CAD.
cuba_cad = obj("Cozinha_Cuba_Dora_torneira_Apurema_1")
ca, cb = bbox(cuba_cad)
ccx, ccy = (ca.x + cb.x) / 2, (ca.y + cb.y) / 2
pedra_coz = obj("Cozinha_Bancada_cozinha_reserva_de_recortes")
pa_, pb_ = bbox(pedra_coz)
bpy.data.objects.remove(cuba_cad)
cuba = prisma_arredondado("Cuba_Dora40", ccx, ccy, 0.40, 0.34, pa_.z - 0.185, pa_.z - 0.0005, 0.06, 0.02, aberto=True)
cuba.data.materials.append(inox)
sol_ = cuba.modifiers.new("Chapa", "SOLIDIFY"); sol_.thickness = 0.0008; sol_.offset = 1.0
ralo, _, pr_ = novo("Ralo"); pr_.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1); pr_.inputs["Metallic"].default_value = 1.0
bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.004, location=(ccx, ccy + 0.06, pa_.z - 0.183), vertices=48)
bpy.context.active_object.data.materials.append(ralo)
cortador = prisma_arredondado("Recorte_cuba", ccx, ccy, 0.40, 0.34, pa_.z - 0.05, pb_.z + 0.05, 0.06)
cortador.hide_render = True; cortador.hide_viewport = True
bo = pedra_coz.modifiers.new("Recorte_cuba", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = cortador; bo.solver = "EXACT"

# Cooktop KE4GC: vidro preto e grelhas de ferro (desenho das grelhas e queimadores ilustrativo).
ck = obj("Cozinha_Cooktop_Electrolux_KE4GC")
ka, kb = bbox(ck)
vidro_preto, _, pv = novo("Vidro_preto_cooktop")
pv.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1); pv.inputs["Roughness"].default_value = 0.03
pv.inputs["Coat Weight"].default_value = 1.0
ck.data.materials.clear(); ck.data.materials.append(vidro_preto)
ferro, _, pf = novo("Ferro_fundido"); pf.inputs["Base Color"].default_value = (0.012, 0.012, 0.012, 1); pf.inputs["Roughness"].default_value = 0.65
alu, _, pa2 = novo("Queimador_aluminio"); pa2.inputs["Base Color"].default_value = (0.35, 0.35, 0.34, 1)
pa2.inputs["Metallic"].default_value = 1.0; pa2.inputs["Roughness"].default_value = 0.5
ztopo = kb.z
xm, ym = (ka.x + kb.x) / 2, (ka.y + kb.y) / 2
for i_, (fx, fy, rq) in enumerate([(-0.15, -0.11, 0.040), (0.15, -0.11, 0.035), (-0.15, 0.11, 0.030), (0.15, 0.11, 0.045)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=rq + 0.012, depth=0.010, location=(xm + fx, ym + fy, ztopo + 0.005), vertices=48)
    bpy.context.active_object.data.materials.append(alu)
    bpy.ops.mesh.primitive_cylinder_add(radius=rq, depth=0.008, location=(xm + fx, ym + fy, ztopo + 0.014), vertices=48)
    bpy.context.active_object.data.materials.append(ferro)
b_, h_, zg = 0.009, 0.022, ztopo + 0.004
for lado in (-1, 1):
    x0_, x1_ = (ka.x + 0.02, xm - 0.005) if lado < 0 else (xm + 0.005, kb.x - 0.02)
    y0_, y1_ = ka.y + 0.02, kb.y - 0.02
    for (a0, a1) in (((x0_, y0_), (x1_, y0_ + b_)), ((x0_, y1_ - b_), (x1_, y1_)), ((x0_, y0_), (x0_ + b_, y1_)),
                     ((x1_ - b_, y0_), (x1_, y1_)), ((x0_, ym - b_ / 2), (x1_, ym + b_ / 2))):
        caixa("Grelha", a0[0], a0[1], zg, a1[0], a1[1], zg + h_, ferro, 0.002)
    xc_ = (x0_ + x1_) / 2
    for yy in (ym - 0.11, ym + 0.11):  # dedos que apoiam a panela sobre cada queimador
        caixa("Grelha", xc_ - b_ / 2, yy - 0.075, zg + 0.008, xc_ + b_ / 2, yy + 0.075, zg + h_, ferro, 0.002)
        caixa("Grelha", xc_ - 0.075, yy - b_ / 2, zg + 0.008, xc_ + 0.075, yy + b_ / 2, zg + h_, ferro, 0.002)

# Luz: plafon Stella EVO 3000 K (difusor emissivo + area) e fita COB 3000 K sob os aereos (posicao ilustrativa).
plaf = obj("Cozinha_Plafon_quadrado_branco001")
qa, qb = bbox(plaf)
emis, nt_e, pe = novo("Difusor_3000K"); pe.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1)
pe.inputs["Emission Color"].default_value = (1.0, 0.80, 0.58, 1); pe.inputs["Emission Strength"].default_value = 6.0
plaf.data.materials.clear(); plaf.data.materials.append(emis)
pl = bpy.data.lights.new("Plafon_cozinha_3000K", "AREA"); pl.shape = "SQUARE"; pl.size = qb.x - qa.x
pl.energy = 45; pl.color = (1.0, 0.80, 0.58)
plo = bpy.data.objects.new("Plafon_cozinha_3000K", pl); sc.collection.objects.link(plo)
plo.location = ((qa.x + qb.x) / 2, (qa.y + qb.y) / 2, qa.z - 0.005)
for nome_, base_ in (("Fita_COB_pia", "P10_Base"), ("Fita_COB_micro", "P13_Prateleira_de_apoio_topo")):
    ba, bb_ = bbox(obj(base_))
    fl = bpy.data.lights.new(nome_, "AREA"); fl.shape = "RECTANGLE"; fl.size = bb_.x - ba.x - 0.03; fl.size_y = 0.012
    fl.energy = 12 * fl.size; fl.color = (1.0, 0.80, 0.58)
    flo = bpy.data.objects.new(nome_, fl); sc.collection.objects.link(flo)
    # Pia: 6 cm atras da frente da base do P10 (acompanha o nicho recuado, Elias 07/12/2026); micro: y fixo.
    flo.location = ((ba.x + bb_.x) / 2, ba.y + 0.06 if nome_ == "Fita_COB_pia" else 6.73, ba.z - 0.004)

# Decoracao da cozinha (ilustrativa): panela esmaltada no cooktop, tabua encostada na parede, limoes Tahiti.
panela = por("pot_enamel_01", (xm - 0.15, ym + 0.11, zg + h_), 30)
esmalte, _, pe2 = novo("Esmalte_grafite"); pe2.inputs["Base Color"].default_value = (0.05, 0.055, 0.06, 1)
pe2.inputs["Roughness"].default_value = 0.22; pe2.inputs["Coat Weight"].default_value = 0.6
for o_ in panela.children_recursive:  # a textura original tem chamas vermelhas pintadas; fica grafite liso
    if o_.type == "MESH":
        o_.data.materials.clear(); o_.data.materials.append(esmalte)
madeira, nt_m, pm = novo("Madeira_tabua")
wv_ = nt_m.nodes.new("ShaderNodeTexWave"); wv_.inputs["Scale"].default_value = 3; wv_.inputs["Distortion"].default_value = 8
wv_.bands_direction = "X"; wv_.inputs["Detail"].default_value = 4
crm = nt_m.nodes.new("ShaderNodeValToRGB"); crm.color_ramp.elements[0].color = (0.42, 0.26, 0.13, 1)
crm.color_ramp.elements[1].color = (0.52, 0.34, 0.18, 1)
nt_m.links.new(wv_.outputs["Fac"], crm.inputs[0]); nt_m.links.new(crm.outputs[0], pm.inputs["Base Color"])
pm.inputs["Roughness"].default_value = 0.55
tab = prisma_arredondado("Tabua_ilustrativa", 0, 0, 0.26, 0.018, 0.0, 0.38, 0.008)
tab.data.materials.append(madeira)
for pg in tab.data.polygons:
    pg.use_smooth = False
mod_bevel(tab, 0.004)
tab.rotation_euler = (math.radians(-12), 0, 0); tab.location = (2.12, pb_.y - 0.11, pb_.z + 0.002)
for i_, (dx, dy) in enumerate([(0.0, 0.0), (0.035, 0.05)]):
    por("food_lime_01", (ccx + 0.27 + dx, ka.y + 0.03 + dy, pb_.z), 70 * i_)


# ---------------------------------------------------------------- 6c. quarto
# Cama atual: viuva com bau 128 x 188 x 64 cm (bau 42 com pes de 5 + colchao 22), no eixo da reserva queen e
# encostada na cabeceira (03_Ambientes/Quarto/README.md; Elias, 29/10/2026). A queen do CAD e so reserva e sai do video.
cab_a, cab_b = bbox(next(o for o in malhas() if o.name.startswith("Cabeceira estofada")))
yc_cama = (cab_a.y + cab_b.y) / 2
x1_cama = cab_a.x; x0_cama = x1_cama - 1.88; y0_cama, y1_cama = yc_cama - 0.64, yc_cama + 0.64
bau_m = tecido_tex("Bau_linho_areia", (0.70, 0.63, 0.52, 1), "rough_linen", 3.0, sheen=0.5)
bau = caixa("Cama_bau", x0_cama, y0_cama, 0.05, x1_cama, y1_cama, 0.42, bau_m); soldar(bau); mod_bevel(bau, 0.012, 4)
pe_m, _, ppe = novo("Pe_cama"); ppe.inputs["Base Color"].default_value = (0.05, 0.04, 0.035, 1); ppe.inputs["Roughness"].default_value = 0.5
for xx in (x0_cama + 0.06, x1_cama - 0.06):
    for yy in (y0_cama + 0.06, y1_cama - 0.06):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.05, location=(xx, yy, 0.025), vertices=24)
        bpy.context.active_object.data.materials.append(pe_m)
lencol_m = tecido_tex("Lencol_offwhite", (0.86, 0.84, 0.80, 1), "rough_linen", 5.0, sheen=0.4)
colchao = caixa("Colchao", x0_cama + 0.005, y0_cama + 0.005, 0.42, x1_cama - 0.005, y1_cama - 0.005, 0.64, lencol_m)
macio(colchao, 0.05)
# Travesseiros (roupa de cama off-white e bege: README do quarto). Sem almofada sobre a cama (Elias, 05/12/2026).
for yy in (yc_cama - 0.31, yc_cama + 0.31):
    tv_ = caixa("Travesseiro", x1_cama - 0.50, yy - 0.31, 0.62, x1_cama - 0.04, yy + 0.31, 0.84, lencol_m)
    macio(tv_, 0.075)
    sb_ = tv_.modifiers.new("Sub", "SUBSURF"); sb_.levels = sb_.render_levels = 1
# Edredom: simulacao de tecido caindo sobre a cama (forma natural, ilustrativa).
bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=64, size=1,
                                location=((x0_cama + x1_cama - 0.55) / 2 - 0.08, yc_cama, 0.80))
edredom = bpy.context.active_object; edredom.name = "Edredom_ilustrativo"
edredom.scale = (1.40, 1.80, 1); bpy.ops.object.transform_apply(scale=True)
edredom.data.materials.append(tecido_tex("Edredom_bege", (0.70, 0.62, 0.50, 1), "rough_linen", 3.0, sheen=0.6))
col_cama = caixa("COL_cama", x0_cama, y0_cama, 0.0, x1_cama, y1_cama, 0.645, bau_m); col_cama.hide_render = True
col_cama.modifiers.new("Col", "COLLISION"); col_cama.collision.cloth_friction = 20
col_piso = caixa("COL_piso_quarto", x0_cama - 0.6, y0_cama - 0.6, -0.05, x1_cama, y1_cama + 0.6, 0.0, bau_m); col_piso.hide_render = True
col_piso.modifiers.new("Col", "COLLISION")
cl_ = edredom.modifiers.new("Cloth", "CLOTH"); cs = cl_.settings
cs.quality = 8; cs.mass = 0.5; cs.tension_stiffness = 12; cs.compression_stiffness = 12; cs.bending_stiffness = 2.0
cl_.collision_settings.distance_min = 0.006; cl_.collision_settings.friction = 40; cs.air_damping = 3
cl_.collision_settings.use_self_collision = False
cl_.point_cache.frame_start = 1; cl_.point_cache.frame_end = 50
for f in range(1, 51):
    sc.frame_set(f)
bpy.context.view_layer.objects.active = edredom
for o in sc.objects:
    o.select_set(o is edredom)
bpy.ops.object.modifier_apply(modifier="Cloth")
bpy.data.objects.remove(col_cama); bpy.data.objects.remove(col_piso)
sc.frame_set(1)
# Peseira de trico verde-oliva: segunda simulacao, caindo sobre o edredom ja assentado.
bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=60, size=1, location=(x0_cama + 0.32, yc_cama, 0.80))
pes = bpy.context.active_object; pes.name = "Peseira_oliva"
pes.scale = (0.42, 1.70, 1); bpy.ops.object.transform_apply(scale=True)
pes.data.materials.append(tecido_tex("Peseira_trico_oliva", (0.27, 0.31, 0.15, 1), "knitted_fleece", 5.0, sheen=0.7, normal=1.2))
edredom.modifiers.new("Col", "COLLISION"); edredom.collision.cloth_friction = 30; edredom.collision.thickness_outer = 0.015
col_cama = caixa("COL_cama2", x0_cama, y0_cama, 0.0, x1_cama, y1_cama, 0.645, bau_m); col_cama.hide_render = True
col_cama.modifiers.new("Col", "COLLISION")
cl2 = pes.modifiers.new("Cloth", "CLOTH"); c2 = cl2.settings
c2.quality = 8; c2.mass = 0.3; c2.tension_stiffness = 10; c2.compression_stiffness = 10; c2.bending_stiffness = 1.0
cl2.collision_settings.distance_min = 0.005; cl2.collision_settings.friction = 60; c2.air_damping = 4
cl2.point_cache.frame_start = 1; cl2.point_cache.frame_end = 40
for f in range(1, 41):
    sc.frame_set(f)
bpy.context.view_layer.objects.active = pes
for o in sc.objects:
    o.select_set(o is pes)
bpy.ops.object.modifier_apply(modifier="Cloth")
edredom.modifiers.remove(edredom.modifiers["Col"]); bpy.data.objects.remove(col_cama)
sc.frame_set(1)
edredom.modifiers.new("Esp", "SOLIDIFY").thickness = 0.025
edredom.modifiers.new("Sub", "SUBSURF").render_levels = 1
for pg in edredom.data.polygons:
    pg.use_smooth = True
pes.modifiers.new("Esp", "SOLIDIFY").thickness = 0.010
pes.modifiers.new("Sub", "SUBSURF").render_levels = 1
for pg in pes.data.polygons:
    pg.use_smooth = True

# Luz do quarto: indireta sob o aereo da cabeceira (D04) e duas arandelas brancas direcionaveis (posicao ilustrativa).
p04a, p04b = bbox(obj("P04_Base"))
ind = bpy.data.lights.new("Indireta_cabeceira_3000K", "AREA"); ind.shape = "RECTANGLE"; ind.size = 0.012
ind.size_y = p04b.y - p04a.y - 0.04; ind.energy = 20; ind.color = (1.0, 0.80, 0.58)
indo = bpy.data.objects.new("Indireta_cabeceira_3000K", ind); sc.collection.objects.link(indo)
indo.location = (p04b.x - 0.03, (p04a.y + p04b.y) / 2, p04a.z - 0.004)
branco, _, pbr = novo("Arandela_branca"); pbr.inputs["Base Color"].default_value = (0.85, 0.85, 0.84, 1); pbr.inputs["Roughness"].default_value = 0.3
parede_x = cab_b.x
# 15 cm acima da posicao anterior: a gaveta de cima do roupeiro aberta chega a 1,08 m e passava pela arandela
# (Elias, 06/12/2026: "suba um pouco a luz de leitura em uma posicao que nao bata"); fundo da cupula em 1,13 m
DZ_ARANDELA = 0.15
for yy in (cab_a.y - 0.10, cab_b.y + 0.10):
    caixa("Arandela_base", parede_x - 0.015, yy - 0.04, 1.02 + DZ_ARANDELA, parede_x, yy + 0.04, 1.10 + DZ_ARANDELA, branco, 0.004)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.10, location=(parede_x - 0.07, yy, 1.03 + DZ_ARANDELA), vertices=32,
                                        rotation=(0, math.radians(60), 0))
    bpy.context.active_object.data.materials.append(branco)
    ar = bpy.data.lights.new("Arandela_3000K", "SPOT"); ar.energy = 4; ar.spot_size = math.radians(55); ar.color = (1.0, 0.80, 0.58)
    ar.shadow_soft_size = 0.02
    aro = bpy.data.objects.new("Arandela_3000K", ar); sc.collection.objects.link(aro)
    aro.location = (parede_x - 0.10, yy, 1.01 + DZ_ARANDELA); aro.rotation_euler = (0, math.radians(-30), 0)
# Sem planta no quarto (Elias, 05/12/2026: "o vaso na quarto tbm").

# ---------------------------------------------------------------- 6d. escritorio
# Sofa-cama Daiane suede cinza-claro (README do escritorio, 29/10/2026); cadeira Ercathe A01 mesh preta.
suede = tecido_tex("Suede_cinza_claro", (0.20, 0.20, 0.21, 1), "rough_linen", 7.0, sheen=0.5, normal=0.3)
mesh_p, nt_m, pm = novo("Mesh_preta"); pm.inputs["Base Color"].default_value = (0.012, 0.012, 0.013, 1)
pm.inputs["Roughness"].default_value = 0.75; pm.inputs["Sheen Weight"].default_value = 0.08
gm = nt_m.nodes.new("ShaderNodeTexWave"); gm.inputs["Scale"].default_value = 400; gm.wave_type = "BANDS"
bm = nt_m.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.25
nt_m.links.new(gm.outputs["Fac"], bm.inputs["Height"]); nt_m.links.new(bm.outputs[0], pm.inputs["Normal"])
plast, _, pp_ = novo("Plastico_preto_acetinado"); pp_.inputs["Base Color"].default_value = (0.015, 0.015, 0.016, 1)
pp_.inputs["Roughness"].default_value = 0.35
tela_m, _, pt_ = novo("Tela_desligada"); pt_.inputs["Base Color"].default_value = (0.004, 0.005, 0.006, 1)
pt_.inputs["Roughness"].default_value = 0.22; pt_.inputs["Coat Weight"].default_value = 0.15
for o in malhas():
    n = o.name
    novo_m = (suede if "Sofa_cama_Daiane" in n else
              mesh_p if n.startswith("Cadeira escrit") and "(tela)" in n else
              plast if n.startswith("Cadeira escrit") else
              tela_m if re.match(r"Escritorio_(Samsung|Notebook_dois_monitores_CH36[24])", n) else None)
    if novo_m:
        o.data.materials.clear(); o.data.materials.append(novo_m)
# Luz: plafon geral 3000 K no centro do teto e fita sob o aereo P17 (README: indireta sob prateleiras, controles separados).
ea, eb = bbox(obj("Escritorio_Bancada_de_trabalho_110")); p17a, p17b = bbox(obj("P17_Base"))
pl_e = bpy.data.lights.new("Plafon_escritorio_3000K", "AREA"); pl_e.shape = "DISK"; pl_e.size = 0.30
pl_e.energy = 9; pl_e.color = (1.0, 0.80, 0.58)
ple = bpy.data.objects.new("Plafon_escritorio_3000K", pl_e); sc.collection.objects.link(ple)
ple.location = ((ea.x + eb.x) / 2, 1.48, 2.45)
fe = bpy.data.lights.new("Fita_aereo_escritorio", "AREA"); fe.shape = "RECTANGLE"; fe.size = 0.012
fe.size_y = p17b.y - p17a.y - 0.04; fe.energy = 8; fe.color = (1.0, 0.80, 0.58)
feo = bpy.data.objects.new("Fita_aereo_escritorio", fe); sc.collection.objects.link(feo)
feo.location = (p17a.x + 0.03, (p17a.y + p17b.y) / 2, p17a.z - 0.004)
# Indireta atras da TV (README: luz com cores); azul-petroleo discreto, ilustrativo.
ta, tb = bbox(obj("Escritorio_Samsung_43_existente"))
ft = bpy.data.lights.new("Indireta_TV_escritorio", "AREA"); ft.shape = "RECTANGLE"; ft.size = 0.02
ft.size_y = tb.y - ta.y - 0.10; ft.energy = 10; ft.color = (0.35, 0.62, 0.70)
fto = bpy.data.objects.new("Indireta_TV_escritorio", ft); sc.collection.objects.link(fto)
por("decorative_book_set_01", (2.74, 1.90, 1.95), 90, LIVROS)  # livros na prateleira alta (ilustrativo)
fto.location = (ta.x + 0.01, (ta.y + tb.y) / 2, (ta.z + tb.z) / 2); fto.rotation_euler = (0, math.radians(90), 0)  # emite para -X, lavando a parede


# ---------------------------------------------------------------- 6e. banheiro
# L02 (README do banheiro): teto 3000 K, espelho 4000 K (barras frontais do CAD) e indireta 3000 K sob o gabinete.
luz4k, _, p4k = novo("Barra_espelho_4000K"); p4k.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1)
p4k.inputs["Emission Color"].default_value = (1.0, 0.90, 0.80, 1); p4k.inputs["Emission Strength"].default_value = 8.0
for o in malhas():
    if o.name.startswith("Banho_Luz_frontal_fixa"):
        o.data.materials.clear(); o.data.materials.append(luz4k)
        a_, b_ = bbox(o)
        lb = bpy.data.lights.new("Espelho_4000K", "AREA"); lb.shape = "RECTANGLE"; lb.size = b_.x - a_.x; lb.size_y = 0.02
        lb.energy = 6; lb.color = (1.0, 0.90, 0.80)
        lbo = bpy.data.objects.new("Espelho_4000K", lb); sc.collection.objects.link(lbo)
        lbo.location = ((a_.x + b_.x) / 2, a_.y - 0.01, (a_.z + b_.z) / 2); lbo.rotation_euler = (math.radians(-90), 0, 0)
pl_b = bpy.data.lights.new("Teto_banheiro_3000K", "AREA"); pl_b.shape = "DISK"; pl_b.size = 0.20
pl_b.energy = 8; pl_b.color = (1.0, 0.80, 0.58)
plb = bpy.data.objects.new("Teto_banheiro_3000K", pl_b); sc.collection.objects.link(plb)
plb.location = (3.45, 4.65, 2.27)
ga, gb_ = bbox(obj("Base original preservada"))
ig = bpy.data.lights.new("Indireta_gabinete_3000K", "AREA"); ig.shape = "RECTANGLE"; ig.size = gb_.x - ga.x - 0.04; ig.size_y = 0.012
ig.energy = 5; ig.color = (1.0, 0.80, 0.58)
igo = bpy.data.objects.new("Indireta_gabinete_3000K", ig); sc.collection.objects.link(igo)
igo.location = ((ga.x + gb_.x) / 2, ga.y + 0.03, ga.z - 0.004)
# Box Livo: o grupo do CAD traz o vidro (002), a parede Sauge do fundo (001), o piso do box (_158) e perfis/
# chuveiro/registro/flexivel; so o painel e vidro, o resto recebe o material certo.
mat_piso_b = obj("Porcelanato Travertino Reale Greige").data.materials[0]
mat_sauge = obj("Sauge — parede da janela do box").data.materials[0]
for o in malhas():
    m_ = re.match(r"Banho_Box_transparente_Addra_Livo_Black_Matte(\d{3})?_\d+", o.name)
    if not m_ or m_.group(1) == "002":
        continue
    o.data.materials.clear()
    o.data.materials.append(mat_piso_b if m_.group(1) is None else mat_sauge if m_.group(1) == "001" else plast)
# Cuba Deca Slim L.13040.17 (apoio, nominal 40 x 30 x 13,5 cm, README do banheiro): casca oca de loucas sobre a caixa do CAD.
louca, _, plo_ = novo("Louca_branca"); plo_.inputs["Base Color"].default_value = (0.93, 0.93, 0.92, 1)
plo_.inputs["Roughness"].default_value = 0.08; plo_.inputs["Coat Weight"].default_value = 0.4
cdc = obj("Banho_Cuba_Deca_Slim"); da, db = bbox(cdc); cdc.hide_render = cdc.hide_viewport = True
dcx, dcy = (da.x + db.x) / 2, (da.y + db.y) / 2
casca = prisma_arredondado("Cuba_Deca_Slim", dcx, dcy, db.x - da.x, db.y - da.y, da.z, db.z, 0.012)
miolo = prisma_arredondado("Cuba_Deca_miolo", dcx, dcy, db.x - da.x - 0.016, db.y - da.y - 0.016, da.z + 0.014, db.z + 0.02, 0.006, 0.02)
bo_ = casca.modifiers.new("Oco", "BOOLEAN"); bo_.operation = "DIFFERENCE"; bo_.solver = "EXACT"; bo_.object = miolo
bpy.context.view_layer.objects.active = casca; bpy.ops.object.modifier_apply(modifier="Oco")
bpy.data.objects.remove(miolo)
casca.data.materials.append(louca)
bv_ = casca.modifiers.new("Bisel", "BEVEL"); bv_.width = 0.002; bv_.segments = 3; bv_.limit_method = "ANGLE"
bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.002, location=(dcx, dcy + 0.05, da.z + 0.0145), vertices=48)
bpy.context.active_object.name = "Valvula_cuba"; bpy.context.active_object.data.materials.append(plast)

# ---------------------------------------------------------------- 6f. lavanderia
# Tanque esculpido no Branco Itauinas (README da lavanderia): 38 x 35 cm internos, 20 cm uteis, no centro da reserva do CAD.
tq = obj("Tanque externo"); ta_, tb_ = bbox(tq); tq.hide_render = tq.hide_viewport = True
pedra_lav = obj("Lavanderia_Bancada_lavanderia_tanque_a_recortar"); la_, lb_ = bbox(pedra_lav)
tcx, tcy = (ta_.x + tb_.x) / 2, (ta_.y + tb_.y) / 2
corte_t = prisma_arredondado("Recorte_tanque", tcx, tcy, 0.38, 0.35, la_.z - 0.05, lb_.z + 0.05, 0.02)
bo_t = pedra_lav.modifiers.new("Tanque", "BOOLEAN"); bo_t.operation = "DIFFERENCE"; bo_t.solver = "EXACT"; bo_t.object = corte_t
corte_t.hide_render = corte_t.hide_viewport = True
bacia = prisma_arredondado("Tanque_Itaunas", tcx, tcy, 0.38, 0.35, lb_.z - 0.20, lb_.z - 0.0005, 0.02, 0.015, aberto=True)
bacia.data.materials.append(pedra_lav.data.materials[0])
bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.002, location=(tcx, tcy + 0.08, lb_.z - 0.199), vertices=48)
bpy.context.active_object.name = "Ralo_tanque"; bpy.context.active_object.data.materials.append(plast)
# Torneira Telca Flex preta (README): nao modelada no CAD; bica ilustrativa atras do tanque.
ty_ = tb_.y + 0.06
for nome_, loc_, dim_ in (("Torneira_tanque_corpo", (tcx, ty_, lb_.z + 0.15), (0.014, 0.014, 0.30)),
                           ("Torneira_tanque_bica", (tcx, ty_ - 0.09, lb_.z + 0.295), (0.012, 0.18, 0.012))):
    bpy.ops.mesh.primitive_cylinder_add(radius=dim_[0], depth=max(dim_[1:]), location=loc_, vertices=32,
                                        rotation=(math.radians(90), 0, 0) if dim_[1] > dim_[2] else (0, 0, 0))
    bpy.context.active_object.name = nome_; bpy.context.active_object.data.materials.append(plast)
# Plafon Firefly 9608 3000 K no teto (posicao com o varal pendente; aqui fora do quadro do varal).
pl_l = bpy.data.lights.new("Plafon_lavanderia_3000K", "AREA"); pl_l.shape = "SQUARE"; pl_l.size = 0.24
pl_l.energy = 14; pl_l.color = (1.0, 0.80, 0.58)
pll = bpy.data.objects.new("Plafon_lavanderia_3000K", pl_l); sc.collection.objects.link(pll)
pll.location = (4.20, 6.40, 2.53)
difusor_l = caixa("Plafon_lavanderia", 4.08, 6.28, 2.535, 4.32, 6.52, 2.55, emis, 0.004)

# ---------------------------------------------------------------- 7. ceu, vista e sol
w = bpy.data.worlds.new("Ceu"); sc.world = w
nt = w.node_tree; bg = nt.nodes["Background"]
hdr = bpy.data.images.load(os.path.join(TEX, "homecoming_center_rooftop_4k.hdr"))
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = hdr
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
lp = nt.nodes.new("ShaderNodeLightPath")
cl = nt.nodes.new("ShaderNodeMix"); cl.data_type = "RGBA"; cl.clamp_result = False
mn = nt.nodes.new("ShaderNodeVectorMath"); mn.operation = "MINIMUM"; mn.inputs[1].default_value = (2.0, 2.0, 2.0)
nt.links.new(env.outputs[0], mn.inputs[0])
nt.links.new(lp.outputs["Is Camera Ray"], cl.inputs["Factor"])
nt.links.new(mn.outputs[0], cl.inputs["A"]); nt.links.new(env.outputs[0], cl.inputs["B"])
nt.links.new(cl.outputs["Result"], bg.inputs[0]); bg.inputs[1].default_value = 0.8

# Sol do HDRI (pixel mais brilhante) -> direcao em coordenadas do Blender.
W, H = hdr.size
px = np.empty(W * H * 4, dtype=np.float32); hdr.pixels.foreach_get(px)
lumv = px.reshape(H, W, 4)[:, :, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
iy, ix = np.unravel_index(int(np.argmax(lumv)), lumv.shape)
u, v = (ix + 0.5) / W, (iy + 0.5) / H
phi, el_hdr = (u - 0.5) * 2 * math.pi, (v - 0.5) * math.pi
az_hdr = math.atan2(math.sin(phi), -math.cos(phi))  # angulo no plano XY do vetor (-cos(phi), sin(phi))


def azimute(az_graus):
    t = math.radians(az_graus - 63.0)  # -Y do modelo ~243 graus; +X ~153 graus
    return Vector((math.sin(t), math.cos(t), 0))


SOL_AZ, SOL_EL = 250.0, 14.0  # fim de tarde de dezembro, ilustrativo
d_des = azimute(SOL_AZ)
mp.inputs["Rotation"].default_value = (0, 0, az_hdr - math.atan2(d_des.y, d_des.x))
print(f"HDRI sol: u={u:.3f} v={v:.3f} elev={math.degrees(el_hdr):.1f}")
dir_sol = d_des * math.cos(math.radians(SOL_EL)) + Vector((0, 0, math.sin(math.radians(SOL_EL))))
sol = bpy.data.lights.new("Sol", "SUN"); sol.energy = 6.0; sol.angle = math.radians(1.2)
sol.color = (1.0, 0.85, 0.68)
so = bpy.data.objects.new("Sol", sol); sc.collection.objects.link(so)
so.rotation_euler = (-dir_sol).to_track_quat("-Z", "Y").to_euler()

fita = bpy.data.lights.new("Fita_TV_3000K", "AREA"); fita.shape = "RECTANGLE"; fita.size = 1.0; fita.size_y = 0.02
fita.energy = 25; fita.color = (1.0, 0.80, 0.58)
fo = bpy.data.objects.new("Fita_TV_3000K", fita); sc.collection.objects.link(fo)
fo.location = (2.40, 2.45, 1.60)  # sob a prateleira alta, lavando o painel para baixo

# ---------------------------------------------------------------- 8. cameras e render
CAMS = {
    "01_jantar_para_janela": ((2.30, 5.35, 1.40), (0.55, 2.10, 0.85), 16, None),
    "02_janela_para_jantar": ((2.00, 2.50, 1.45), (0.70, 4.90, 0.80), 16, None),
    "03_sofa_para_tv": ((0.30, 3.45, 1.15), (2.35, 2.40, 1.00), 20, None),
    "04_detalhe_sofa": ((1.55, 3.35, 0.78), (0.35, 2.60, 0.68), 50, 2.0),
    "11_cozinha_frontal": ((2.25, 5.05, 1.55), (2.20, 7.00, 1.15), 16, None),
    "12_cozinha_diagonal": ((3.40, 5.70, 1.45), (1.40, 6.80, 1.20), 18, None),
    "13_detalhe_pia": ((2.10, 6.05, 1.30), (2.75, 6.75, 0.95), 35, 2.8),
    "21_quarto_entrada": ((4.30, 3.75, 1.55), (7.30, 2.20, 0.75), 16, None),
    "22_quarto_janela": ((5.10, 1.12, 1.55), (7.20, 2.70, 0.80), 14, None),
    "23_detalhe_cama": ((5.60, 3.05, 1.00), (7.10, 1.90, 0.65), 30, 2.8),
    "31_escritorio_porta": ((2.85, 2.75, 1.55), (4.10, 0.30, 0.85), 14, None),
    "32_escritorio_sofa_para_tv": ((4.40, 2.55, 1.40), (2.85, 0.55, 0.95), 16, None),
    "33_detalhe_bancada": ((3.95, 1.30, 1.40), (3.55, 0.20, 0.95), 24, 4.0),
    "41_banheiro_porta": ((3.22, 4.02, 1.62), (3.75, 5.25, 0.95), 12, None),
    "42_banheiro_pia_para_box": ((2.95, 4.40, 1.60), (4.60, 5.00, 1.00), 14, None),
    "43_detalhe_cuba": ((3.35, 4.45, 1.30), (3.06, 5.05, 0.92), 30, 2.8),
    "51_lavanderia_da_cozinha": ((2.80, 5.60, 1.60), (4.40, 6.75, 0.95), 14, None),
    "52_lavanderia_janela": ((4.65, 5.60, 1.60), (3.60, 6.80, 0.90), 14, None),
    "53_detalhe_tanque": ((4.35, 5.95, 1.45), (4.58, 6.60, 0.90), 30, 2.8),
}
for nome, (pos, alvo, mm, fstop) in CAMS.items():
    cd = bpy.data.cameras.new(nome); cd.lens = mm; cd.sensor_width = 36; cd.clip_start = 0.05
    co = bpy.data.objects.new(nome, cd); sc.collection.objects.link(co)
    co.location = pos; co.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(alvo) - Vector(pos)).length

sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for dv in prefs.devices:
    dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples = 64 if MODO == "preview" else 512
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10; sc.cycles.transparent_max_bounces = 12
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if MODO == "preview" else (1920, 1080)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 1.0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Apartamento_R55.blend"))
for nome in CAMS:
    if SO_CAMS and nome not in SO_CAMS:
        continue
    sc.camera = bpy.data.objects[nome]
    sc.render.filepath = os.path.join(OUT, f"{nome}_{MODO}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", nome)
