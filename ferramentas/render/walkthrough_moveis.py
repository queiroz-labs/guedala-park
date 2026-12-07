# MEDIDAS: nao se aplica - so anima movimentos ja definidos no CAD (movimentos gravados por amostrar_movimentos.py)
"""Walkthrough parte 2: o mesmo plano-sequencia, com paradas em que portas e gavetas abrem e fecham.

Nao roda sozinho: walkthrough.py executa este arquivo quando WALK_EXTRA aponta para ele, logo antes de gravar a
camera. Ele troca a linha do tempo (a camera desacelera, para, os moveis abrem e fecham, e o passeio segue) e anima
as pecas com os deslocamentos rigidos gravados do CAD (WALK_MOV: JSONs de amostrar_movimentos.py, separados por ;).
Roteiro e tempos: Elias, 06/12/2026 ("cozinha alto 8 s", "lavanderia 4 s", "banheiro 5 s"); gavetas de baixo para cima,
uma inteira de cada vez; portas de correr um lado inteiro, depois o outro; cesto da lavanderia (Elias, 06/12/2026).
"""
import json, re
from mathutils import Matrix, Quaternion

RAMPA = 0.8  # s para desacelerar ate parar e para voltar a andar
ENTRA = 1.0  # s a mais para a camera chegar ao enquadramento antes de abrir (e voltar ao trajeto depois de fechar)
ABRE, FECHA = 1.6, 1.4  # s de cada movimento

# (segundo do walkthrough original, duracao, enquadramento, eventos); enquadramento: None, alvo (x, y, z)
# ou (posicao, alvo) quando a camera sai do trajeto para ver melhor (volta a ele ao fim da parada)
# evento: (inicio relativo, controle, propriedade, valor, segura) -> abre em ABRE s, fica `segura` s, fecha em FECHA s
def _porta(t, c, segura, prop="Abertura", v=86):
    return (t, c, prop, v, segura)

def _gavetas(t0, itens, mostra=0.8, pausa=0.4):
    """Gavetas de baixo para cima: cada uma abre inteira antes da seguinte; fecham juntas depois de `mostra` s.
    Devolve (eventos, instante em que terminam de fechar)."""
    fim = t0 + len(itens) * ABRE + (len(itens) - 1) * pausa + mostra
    ev = [(t0 + k * (ABRE + pausa), c, "Extensao", v, fim - (t0 + k * (ABRE + pausa) + ABRE)) for k, (c, v) in enumerate(itens)]
    return ev, fim + FECHA


def _correr(t0, c, prop, v, dentro=(), mostra=1.0):
    """Porta de correr abre inteira, mostra (abrindo as gavetas de dentro, se houver), fecha. Devolve (eventos, fim)."""
    ev, t = [], t0 + ABRE + 0.2
    if dentro:
        g, t = _gavetas(t, dentro); ev += g; t += 0.1
    else:
        t += mostra
    return [(t0, c, prop, v, t - t0 - ABRE)] + ev, t + FECHA


_coz_gav, _coz_fim = _gavetas(0.2, [("Gaveta007", 400), ("Gaveta004", 500), ("Gaveta005", 500), ("Gaveta006", 500)])
_esc_gav, _esc_fim = _gavetas(0.2, [("Gaveta008", 400), ("Gaveta009", 400)])
_r14, _t = _correr(0.2, "ControleCorrerR14", "Deslocamento", 600, [("Gaveta", 500), ("Gaveta001", 500)])
_r001, _rou_fim = _correr(_t + 0.2, "ControleCorrerR001", "Deslocamento", 600, [("Gaveta002", 500), ("Gaveta003", 500)])
_m002, _t = _correr(0.2, "ControleCorrerR002", "Deslocamento", 600)
_m003, _mal_fim = _correr(_t + 0.2, "ControleCorrerR003", "Deslocamento", 600)
_bce, _t = _correr(0.3, "BC43_Controle", "CursoEsquerda", 268, mostra=0.6)
_bcd, _ban_fim = _correr(_t + 0.1, "BC43_Controle", "CursoDireita", 233, mostra=0.6)
_seg = lambda fim, t: fim - FECHA - t - ABRE  # porta de giro que fica aberta ate o fim da sequencia

PARADAS = [
    (9.0, 8.0, (2.30, 7.00, 1.80), [_porta(0.2 + 0.15 * i, c, 3.6 - 0.15 * i) for i, c in enumerate(
        ["ControlePortaR009", "ControlePortaR008", "ControlePortaR007", "ControlePortaR006",
         "ControlePortaR005", "ControlePortaR004", "ControlePortaR003", "ControlePortaR002"])]),
    (9.0, _coz_fim + 0.3, (2.30, 6.90, 0.45), [
        _porta(0.2, "ControlePortaR001", _seg(_coz_fim, 0.2)), _porta(0.3, "ControlePortaR10", _seg(_coz_fim, 0.3)),
        ] + _coz_gav),
    (15.5, 4.0, ((3.55, 5.45, 1.60), (3.95, 6.70, 1.95)), [_porta(0.2, "ControlePortaR011", 0.6), _porta(0.3, "ControlePortaR010", 0.5)]),
    (15.5, 4.0, (4.70, 6.55, 0.25), [_porta(0.3, "ControleCestoR15", 0.8, "Abertura", 55)]),
    (24.5, 7.8, ((0.80, 5.75, 1.85), (0.35, 4.55, 0.15)), [("ALMOFADAS", 0.2, 7.5), _porta(1.2, "BancoR43_Controle", 2.4, "Abertura1", 90),
                       _porta(1.4, "BancoR43_Controle", 2.2, "Abertura2", 90)]),
    (49.5, _ban_fim + 0.3, (3.15, 5.20, 0.95), [_porta(0.2, "ControlePortaR020", _seg(_ban_fim, 0.2)),
                       _porta(0.3, "ControlePortaR019", _seg(_ban_fim, 0.3))] + _bce + _bcd),
    (61.0, _esc_fim + 0.3, None, _esc_gav),
    (66.5, 4.0, ((3.05, 1.90, 1.45), (4.45, 1.90, 2.05)), [_porta(0.2 + 0.12 * i, c, 0.6 - 0.12 * i) for i, c in enumerate(
        ["ControlePortaR014", "ControlePortaR013", "ControlePortaR012", "ControlePortaR11"])]),
    (80.7, _rou_fim + 0.3, (6.10, 3.30, 1.10), _r14 + _r001),
    (80.7, _mal_fim + 0.3, (6.05, 3.32, 2.05), _m002 + _m003),
    (80.7, 5.0, ((6.30, 2.15, 1.60), (7.00, 3.05, 2.25)), [_porta(0.2, "ControleCantoR35", 1.6, "AberturaA"),  # aereo do canto do quarto
                                     _porta(0.6, "ControleCantoR35", 1.2, "AberturaB")]),
    (82.5, 5.0, (7.25, 2.00, 1.95), [_porta(0.2 + 0.12 * i, c, 1.6 - 0.12 * i) for i, c in enumerate(
        ["ControleVizinhaR18", "ControlePortaR017", "ControlePortaR016", "ControlePortaR015"])]),
]
# a camera ganha ENTRA s para chegar (e para sair, se a parada seguinte nao for no mesmo ponto); eventos deslocados
_encadeada = [i + 1 < len(PARADAS) and abs(PARADAS[i + 1][0] - p[0]) < 1e-6 for i, p in enumerate(PARADAS)]
PARADAS = [(ts, dur + ENTRA + (0 if _encadeada[i] else ENTRA), enq,
            [(e[0], e[1] + ENTRA, e[2] + ENTRA) if e[0] == "ALMOFADAS" else (e[0] + ENTRA,) + tuple(e[1:]) for e in ev])
           for i, (ts, dur, enq, ev) in enumerate(PARADAS)]
print("PT2 duracoes:", [round(p[1], 1) for p in PARADAS], flush=True)

# ---------- linha do tempo: quadro novo -> segundo do walkthrough original ----------
_orig, _parada_de = [], []  # por quadro novo: segundo original e (indice da parada, tempo dentro dela) ou None
t, k, dt = 0.0, 0, 1.0 / FPS
paradas = sorted(enumerate(PARADAS), key=lambda p: (p[1][0], p[0]))
fila = list(paradas)
T = 0.0
while t < DUR - 1e-9:
    if fila and t >= fila[0][1][0] - RAMPA / 2 - 1e-9:
        i, (ts, dur, alvo, ev) = fila.pop(0)
        # desacelera: percorre RAMPA/2 s de original em RAMPA s
        for j in range(int(round(RAMPA * FPS))):
            u = (j + 0.5) / (RAMPA * FPS); t += dt * (1 - u); _orig.append(min(t, ts)); _parada_de.append((i, -RAMPA + j * dt))
        t = ts
        for j in range(int(round(dur * FPS))):
            _orig.append(ts); _parada_de.append((i, j * dt))
        mesma = fila and abs(fila[0][1][0] - ts) < 1e-6
        if not mesma:
            for j in range(int(round(RAMPA * FPS))):
                u = (j + 0.5) / (RAMPA * FPS); t += dt * u; _orig.append(t); _parada_de.append((i, dur + j * dt))
        continue
    _orig.append(t); _parada_de.append(None); t += dt
_orig.append(DUR); _parada_de.append(None)
N = len(_orig)
print("PT2 quadros", N, "duracao %.1f s" % (N / FPS), flush=True)

_posicionar_original, _obturador_original = posicionar, obturador


def _enq(e):
    """(posicao ou None, alvo ou None) de um enquadramento."""
    if e is None:
        return None, None
    if isinstance(e[0], (tuple, list)):
        return Vector(e[0]), Vector(e[1])
    return None, Vector(e)


def _alvo_parada(f, pos):
    """(posicao, alvo, peso) da camera numa parada. Chegada e saida em RAMPA + ENTRA s, com suavizacao; entre duas
    paradas no mesmo ponto a camera passa de um enquadramento ao outro no mesmo tempo, sem saltar (sem posicao
    propria, vale a posicao do trajeto)."""
    p = _parada_de[min(f, N - 1)]
    if not p:
        return None, None, 0
    i, tt = p; ts, dur, enq, ev = PARADAS[i]
    P1, A1 = _enq(enq); P1 = P1 if P1 is not None else pos
    ant = PARADAS[i - 1] if i > 0 and _encadeada[i - 1] else None
    u = _suave((tt + RAMPA) / (RAMPA + ENTRA))
    if ant is not None and tt < ENTRA:
        P0, A0 = _enq(ant[2]); P0 = P0 if P0 is not None else pos
        if A0 is not None and A1 is not None:
            return P0.lerp(P1, u), A0.lerp(A1, u), 1.0
    if A1 is None:
        return None, None, 0
    w = u if tt < ENTRA else 1.0
    if not _encadeada[i] and tt > dur - ENTRA:
        w = _suave((dur + RAMPA - tt) / (RAMPA + ENTRA))
    return P1, A1, w


def posicionar(f, anterior=None):
    fi = int(round(f)); pos = _posicionar_original(_orig[min(fi, N - 1)] * FPS, anterior)
    P, alvo, w = _alvo_parada(fi, pos.copy())
    if alvo is not None and w > 0:
        pos = pos.lerp(P, w); cam.location = pos
        # gira e inclina a camera para o alvo da parada, misturando com o olhar do passeio (nivelado)
        d = alvo - pos
        q0 = cam.rotation_euler.to_quaternion(); q1 = d.to_track_quat("-Z", "Y")
        q = q0.slerp(q1, w)
        cam.rotation_euler = q.to_euler("XYZ", anterior) if anterior else q.to_euler()
        cd.shift_y = (1 - w) * cd.shift_y
        cd.dof.focus_distance = (1 - w) * cd.dof.focus_distance + w * max(0.5, d.length)
    return pos


def obturador(f, limite=GIRO_MAX):
    return _obturador_original(_orig[min(int(round(f)), N - 1)] * FPS, limite)


# ---------- movimentos do CAD -> objetos do Blender ----------
def _mat(b, q):
    m = Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4(); m.translation = Vector(b) / 1000
    return m


MOV = {}  # (controle, propriedade) -> {nome FreeCAD: (label, M0, [(fracao, translacao m, quaternion)])}
for arq in [a for a in os.environ.get("WALK_MOV", "").split(";") if a]:
    dados = json.load(open(arq, encoding="utf-8"))
    for c in dados["ctl"]:
        ent = MOV.setdefault((c["obj"], c["prop"]), {})
        movidos = set().union(*[set(m) for f, m in c["amostras"]])
        for k in movidos:
            lab, b0, q0 = dados["base"][k]
            pts = [(0.0, Vector(b0) / 1000, Quaternion((q0[3], q0[0], q0[1], q0[2])))]
            for f, m in c["amostras"]:
                lb, b, q = m.get(k, (lab, b0, q0))
                pts.append((f, Vector(b) / 1000, Quaternion((q[3], q[0], q[1], q[2]))))
            ent[k] = (lab, _mat(b0, q0), pts)


def _pose(pts, s):
    """Posicao global da peca na fracao s do curso, entre as amostras gravadas do CAD (a cada 1/8)."""
    for (f0, t0, q0), (f1, t1, q1) in zip(pts, pts[1:]):
        if s <= f1 + 1e-9:
            u = 0 if f1 == f0 else (s - f0) / (f1 - f0)
            M = q0.slerp(q1, u).to_matrix().to_4x4(); M.translation = t0.lerp(t1, u); return M
    f, t, q = pts[-1]; M = q.to_matrix().to_4x4(); M.translation = t; return M


def _base(n):
    return re.sub(r"\.\d{3}$", "", n)


_por_nome = {}
for o in bpy.data.objects:
    _por_nome.setdefault(_base(o.name), []).append(o)


def _achar(label, M0):
    cand = _por_nome.get(label, [])
    if not cand:
        cand = [o for b, os_ in _por_nome.items() if len(b.encode()) >= 50 and label.startswith(b) for o in os_]
    if not cand:
        return None
    o = min(cand, key=lambda o: (o.matrix_world.translation - M0.translation).length)
    return o if (o.matrix_world.translation - M0.translation).length < 0.03 else None


ANIM = {}  # (controle, prop) -> [(objeto, M0 do blender, D)]
faltam = 0
for chave, ent in MOV.items():
    achados = {}
    for k, (lab, M0, pts) in ent.items():
        o = _achar(lab, M0)
        if o is None:
            faltam += 1; continue
        achados[o.name] = (o, (M0.inverted(), pts))
    # anima so o objeto mais alto da hierarquia que se move junto
    lista = []
    for nome, (o, D) in achados.items():
        p, sobe = o.parent, False
        while p is not None:
            if p.name in achados:
                sobe = True; break
            p = p.parent
        if not sobe:
            lista.append((o, o.matrix_world.copy(), D))
    ANIM[chave] = lista
    print("PT2 mov", chave, "pecas", len(lista), flush=True)
print("PT2 objetos sem par no Blender:", faltam, flush=True)


def _suave(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


# curva de cada controle: lista de (quadro, fracao)
curvas = {}
inicio_parada = {}
for f, p in enumerate(_parada_de):
    if p and p[1] == 0 and p[0] not in inicio_parada:
        inicio_parada[p[0]] = f
for i, (ts, dur, alvo, ev) in enumerate(PARADAS):
    f0 = inicio_parada[i]
    for e in ev:
        if e[0] == "ALMOFADAS":
            continue
        t0, c, prop, v, segura = e
        frac_max = 1.0  # valores do roteiro sao os maximos gravados
        a, b_, c_, d_ = f0 + t0 * FPS, f0 + (t0 + ABRE) * FPS, f0 + (t0 + ABRE + segura) * FPS, f0 + (t0 + ABRE + segura + FECHA) * FPS
        curvas.setdefault((c, prop), []).append((a, b_, c_, d_, frac_max))

for chave, janelas in curvas.items():
    pecas = ANIM.get(chave, [])
    if not pecas:
        print("AVISO sem pecas", chave); continue
    quadros = set()
    for a, b_, c_, d_, fm in janelas:
        quadros |= {int(a) - 1, int(d_) + 1} | set(range(int(a), int(d_) + 1))
    for o, M0, D in pecas:
        o.rotation_mode = "QUATERNION"
        for f in sorted(quadros):
            s = 0.0
            for a, b_, c_, d_, fm in janelas:
                if a <= f <= d_:
                    s = fm * (_suave((f - a) / (b_ - a)) if f < b_ else 1.0 if f <= c_ else 1 - _suave((f - c_) / (d_ - c_)))
            o.matrix_world = _pose(D[1], s) @ D[0] @ M0
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)

# almofadas do banco: sobem e somem antes de abrir as tampas, voltam depois
for i, (ts, dur, alvo, ev) in enumerate(PARADAS):
    for e in ev:
        if e[0] != "ALMOFADAS":
            continue
        f0 = inicio_parada[i]; a = f0 + int(e[1] * FPS); z = f0 + int(e[2] * FPS)
        almofadas = [o for o in bpy.data.objects if _base(o.name).startswith("Almofada ") and "retirar" in o.name]
        print("PT2 almofadas", [o.name for o in almofadas], flush=True)
        for o in almofadas:
            z0 = o.location.z
            for f, dz, vis in ((a - 1, 0, True), (a, 0, True), (a + 18, 0.45, True), (a + 19, 0.45, False),
                               (z - 19, 0.45, False), (z - 18, 0.45, True), (z, 0, True)):
                o.location.z = z0 + dz; o.keyframe_insert("location", frame=f)
                o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f)
            o.location.z = z0
print("PT2 paradas (quadro inicial):", {i: inicio_parada[i] for i in sorted(inicio_parada)}, flush=True)
