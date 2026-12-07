# MEDIDAS: oficial - cursos maximos dos controles do modelo vigente (ferramentas/verificar_modelo/movimentos.json)
"""Grava os movimentos rigidos do CAD para o walkthrough parte 2 (walkthrough_moveis.py). So leitura: muda os
controles em memoria, le getGlobalPlacement() de cada objeto e nunca salva o .FCStd.

Uso: MOV_SAIDA=<pasta> freecadcmd amostrar_movimentos.py   (gera mov_cad.json, mov_cad_roupa.json, mov_cad_roupa2.json)
Cada controle e amostrado em 1/8, 2/8 ... 1 do curso; so entram objetos que se movem (> 0,05 mm ou rotacao).
As gavetas do roupeiro dependem das portas de correr (ExtensaoEfetiva): sao amostradas com a porta do lado aberta.
"""
import FreeCAD as App, json, os, sys, time

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODELO = os.path.join(RAIZ, "02_Modelo_3D", "Guedala_Park_R55_Berlin.FCStd")
SAIDA = os.environ["MOV_SAIDA"]  # por variavel: o freecadcmd tentaria abrir um argumento como arquivo
FRACOES = (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0)

PORTA = lambda n: (n, "Abertura", 86)
GERAL = [PORTA("ControlePortaR%03d" % i) for i in range(2, 10)] + [
    PORTA("ControlePortaR001"), PORTA("ControlePortaR10"), ("ControleCantoR35", "AberturaA", 86), ("ControleCantoR35", "AberturaB", 86),
    ("Gaveta004", "Extensao", 500), ("Gaveta005", "Extensao", 500), ("Gaveta006", "Extensao", 500), ("ControleCestoR15", "Abertura", 55),
    PORTA("ControlePortaR010"), PORTA("ControlePortaR011"), ("BancoR43_Controle", "Abertura1", 90), ("BancoR43_Controle", "Abertura2", 90),
    PORTA("ControlePortaR019"), PORTA("ControlePortaR020"), ("BC43_Controle", "CursoEsquerda", 268), ("BC43_Controle", "CursoDireita", 233),
    PORTA("ControlePortaR014"), PORTA("ControlePortaR013"), PORTA("ControlePortaR012"), PORTA("ControlePortaR11"),
    ("Gaveta008", "Extensao", 400), ("Gaveta009", "Extensao", 400), ("Gaveta007", "Extensao", 400),
    PORTA("ControleVizinhaR18"), PORTA("ControlePortaR017"), PORTA("ControlePortaR016"), PORTA("ControlePortaR015")] + [
    ("ControleCorrer" + r, "Deslocamento", 600) for r in ("R001", "R14", "R002", "R003")]
LOTES = [("mov_cad.json", None, GERAL),
         ("mov_cad_roupa.json", "ControleCorrerR14", [("Gaveta", "Extensao", 500), ("Gaveta001", "Extensao", 500)]),
         ("mov_cad_roupa2.json", "ControleCorrerR001", [("Gaveta002", "Extensao", 500), ("Gaveta003", "Extensao", 500)])]


def pose(d):
    r = {}
    for o in d.Objects:
        if not hasattr(o, "Placement") or o.TypeId.startswith("App::Origin") or o.TypeId in ("App::Line", "App::Plane"):
            continue
        try:
            p = o.getGlobalPlacement()
        except Exception:
            continue
        r[o.Name] = (o.Label, tuple(p.Base), tuple(p.Rotation.Q))
    return r


def mexeu(a, b):
    (_, b0, q0), (_, b1, q1) = a, b
    return (max(abs(x - y) for x, y in zip(b0, b1)) > 0.05 or
            (max(abs(x - y) for x, y in zip(q0, q1)) > 1e-5 and max(abs(x + y) for x, y in zip(q0, q1)) > 1e-5))


for arquivo, porta, ctl in LOTES:
    d = App.openDocument(MODELO); t0 = time.time()
    if porta:
        d.getObject(porta).Deslocamento = 600
    d.recompute(); base = pose(d); saida = {"base": {}, "ctl": []}
    for n, prop, mx in ctl:
        o = d.getObject(n); v0 = getattr(o, prop); amostras = []
        for f in FRACOES:
            setattr(o, prop, mx * f if hasattr(v0, "Value") else v0.__class__(mx * f)); d.recompute(); p = pose(d)
            amostras.append((f, {k: v for k, v in p.items() if mexeu(base[k], v)}))
        setattr(o, prop, v0); d.recompute()
        for f, mov in amostras:
            for k in mov:
                saida["base"][k] = base[k]
        saida["ctl"].append({"obj": n, "prop": prop, "max": mx, "label": o.Label, "amostras": amostras})
        print(arquivo, n, prop, len(amostras[-1][1]), round(time.time() - t0, 1), flush=True)
    json.dump(saida, open(os.path.join(SAIDA, arquivo), "w", encoding="utf-8"), ensure_ascii=False)
    App.closeDocument(d.Name)  # fecha sem salvar
