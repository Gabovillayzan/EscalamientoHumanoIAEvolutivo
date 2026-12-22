"""Genera las figuras del artículo (es/en) y el carrusel de LinkedIn a partir de los CSV de resultados.

Requiere Google Chrome (o Chromium), Pillow, pandas, pymupdf y la fuente Inter.
Uso: python figuras.py <carpeta resultados> <carpeta salida>
"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import pymupdf
from PIL import ImageFont

RES, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FUENTE = subprocess.run(["fc-match", "-f", "%{file}", "Inter:bold"], capture_output=True, text=True).stdout
INK, MUT, LINE, BG, CARD, NAVY = "#0f172a", "#475569", "#cbd5e1", "#f7f9fc", "#ffffff", "#0b1f3a"
IA, PER, REG, EXP = "#2563eb", "#c2410c", "#0f766e", "#64748b"   # IA, persona, regla evolutiva, regla experta
IAT, PERT, REGT = "#e3ecfd", "#fdeadf", "#dcf1ee"
AVISOS = []

rd = lambda f: pd.read_csv(os.path.join(RES, f))
pol, rob = rd("robustez/politicas_riesgo_controlado.csv"), rd("robustez/robustez_resumen.csv").set_index("caso")
pal = rd("robustez/aporte_palancas.csv").groupby("variante").f1.mean()
err = rd("robustez/errores_por_severidad.csv").set_index("politica")
det = rd("robustez/robustez_detalle.csv"); expd = det[(det.caso == "Base") & (det.politica == "experta")].iloc[0]
base = rob.loc["Base"]


def num(v, d, g): return f"{v:.{d}f}".replace(".", "," if g == "es" else ".")

def T(x, y, s, z=32, w=400, c=INK, a="start", lim=(56, 1004), lh=1.28):
    o = ""
    for i, l in enumerate(s.split("|")):
        n = ImageFont.truetype(FUENTE, 100).getlength(l) * z / 100 * (1 if w >= 600 else .95)
        x0 = x - (0 if a == "start" else n if a == "end" else n / 2)
        if x0 < lim[0] - 2 or x0 + n > lim[1] + 2: AVISOS.append(f"{l!r}: {x0:.0f} a {x0+n:.0f}")
        l = l.replace("&", "&amp;").replace("<", "&lt;")
        o += f'<text x="{x}" y="{y+i*z*lh:.1f}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{l}</text>'
    return o

def R(x, y, w, h, f=CARD, r=14, s="none", sw=2, ex=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {ex}/>'
def P(d, c=INK, w=4, m=True, ex=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {"marker-end=" + chr(34) + "url(#m)" + chr(34) if m else ""} {ex}/>'
def G(x, y, k, b): return f'<g transform="translate({x} {y}) scale({k})">{b}</g>'
def chip(x, y, k=1, c=IA):  # IA: procesador
    pin = "".join(f"M{v} 6V20M{v} 80V94M6 {v}H20M80 {v}H94" for v in (34, 50, 66))
    return G(x, y, k, f'<path d="{pin}" stroke="{c}" stroke-width="6" stroke-linecap="round"/><rect x="20" y="20" width="60" height="60" rx="12" fill="{c}"/><rect x="37" y="37" width="26" height="26" rx="5" fill="none" stroke="#fff" stroke-width="5"/>')
def per(x, y, k=1, c=PER): return G(x, y, k, f'<circle cx="50" cy="29" r="20" fill="{c}"/><path d="M12 92Q12 56 50 56T88 92Z" fill="{c}"/>')
def doc(x, y, k=1, c=INK, m=""): return G(x, y, k, f'<rect x="16" y="8" width="68" height="84" rx="9" fill="#fff" stroke="{c}" stroke-width="5"/>' + (m or f'<path d="M32 34H68M32 50H68M32 66H54" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'))
OK = f'<path d="M32 51L45 64L69 38" stroke="{IA}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
DUDA = f'<path d="M50 32V54" stroke="{PER}" stroke-width="9" stroke-linecap="round"/><circle cx="50" cy="70" r="5.5" fill="{PER}"/>'

TX = {"es": dict(
    sev=("Crítico", "Medio", "Bajo"), regla="Regla de|derivación", ia="Agente de IA", ias="intenta resolver", pe="6 especialistas", pes="cola compartida",
    si="supera el umbral", no="no lo supera", fallo="falla y agota intentos", tick="20 tickets por hora",
    exp="Regla experta", evo="Reglas evolutivas", costo="Costo simulado por ticket", riesgo="riesgo",
    umb="Puntaje de confianza mínimo para que la IA lo intente", refe="regla experta: 0,80", rango="Punto: promedio de 15 corridas. Barra: del mínimo al máximo.",
    errt="Errores silenciosos por cada 100 tickets", ert2="Total", 
    pal=("Regla experta", "Umbral por severidad", "+ reintentos", "+ ajuste por cola"),
    robt="Cambio del costo frente a la regla experta", rob=("Escenario base", "Costo humano a la mitad", "Costo humano al doble", "Se detecta 40% de los errores", "Se detecta 80% de los errores", "IA con doble sobreconfianza", "Pesos de error más parejos", "Demanda 20% menor", "Demanda 20% mayor"),
    robr="riesgo mayor que la experta", loop=(("Generar", "60 reglas|candidatas"), ("Simular", "costo y riesgo|de cada una"), ("Seleccionar", "los mejores|equilibrios"), ("Combinar", "cruce y|mutación")), rep="50 generaciones, 3.000 evaluaciones por corrida",
    px="Costo por ticket (unidades simuladas)", py="Riesgo ponderado", pg="Mejores umbrales únicos", pc="Selección a riesgo controlado", mej="mejor",
    hx="Tamaño de población", hy="Hipervolumen (más alto es mejor)", hg="umbral único", bx="Reglas simuladas", be="NSGA-II", ba="Búsqueda aleatoria", bg="Grilla por severidad"),
 "en": dict(
    sev=("Critical", "Medium", "Low"), regla="Escalation|rule", ia="AI agent", ias="tries to resolve", pe="6 specialists", pes="shared queue",
    si="above threshold", no="below threshold", fallo="fails, no tries left", tick="20 tickets per hour",
    exp="Expert rule", evo="Evolved rules", costo="Simulated cost per ticket", riesgo="risk",
    umb="Minimum confidence score for the AI to try", refe="expert rule: 0.80", rango="Dot: mean of 15 runs. Bar: minimum to maximum.",
    errt="Silent errors per 100 tickets", ert2="Total",
    pal=("Expert rule", "Threshold by severity", "+ retries", "+ queue adjustment"),
    robt="Change in cost against the expert rule", rob=("Base scenario", "Human cost halved", "Human cost doubled", "40% of errors detected", "80% of errors detected", "AI twice as overconfident", "Flatter error weights", "Demand 20% lower", "Demand 20% higher"),
    robr="higher risk than the expert rule", loop=(("Generate", "60 candidate|rules"), ("Simulate", "cost and risk|of each one"), ("Select", "the best|trade-offs"), ("Combine", "crossover and|mutation")), rep="50 generations, 3,000 evaluations per run",
    px="Cost per ticket (simulated units)", py="Weighted risk", pg="Best single thresholds", pc="Risk-controlled selection", mej="better",
    hx="Population size", hy="Hypervolume (higher is better)", hg="single threshold", bx="Rules simulated", be="NSGA-II", ba="Random search", bg="Grid by severity")}

# ---------- figuras (lienzo de 1060 de ancho, márgenes de 80) ----------
def f_ruta(g, y=0):
    t = TX[g]; b = T(80, y+40, t["tick"], 28, 600, MUT)
    for i, (n, p) in enumerate(zip(t["sev"], (15, 35, 50))):
        yy = y+70+i*90; b += R(80, yy, 230, 70, CARD, 10, LINE) + T(98, yy+45, n, 28, 600) + T(294, yy+45, f"{p}%", 28, 600, MUT, "end")
        b += P(f"M310 {yy+35}H344" + (f"V{y+195}" if i != 1 else ""), MUT, 3, False)
    b += P(f"M344 {y+195}H384", MUT, 3)
    b += R(396, y+110, 190, 170, REGT, 14, REG, 3) + T(491, y+186, t["regla"], 30, 700, a="middle")
    b += P(f"M586 {y+150}H630V{y+85}H686", IA) + P(f"M586 {y+240}H630V{y+325}H686", PER)
    b += R(698, y+20, 282, 130, IAT) + chip(710, y+50, .66) + T(784, y+78, t["ia"], 27, 700) + T(784, y+112, t["ias"], 22, 400, MUT)
    b += R(698, y+260, 282, 130, PERT) + per(710, y+290, .66) + T(784, y+318, t["pe"], 25, 700) + T(784, y+352, t["pes"], 22, 400, MUT, lim=(56, 985))
    b += P(f"M850 {y+150}V{y+248}", PER, 3, ex='stroke-dasharray="8 7"') + T(836, y+208, t["fallo"], 21, 400, MUT, "end")
    return b + T(396, y+72, t["si"], 23, 600, IA) + T(396, y+330, t["no"], 23, 600, PER)

def f_costo(g, y=0, h=110):
    t = TX[g]; b = ""
    for i, (n, c, r, k) in enumerate(((t["exp"], base.costo_experta, base.riesgo_experta, EXP), (t["evo"], base.costo_evolutiva, base.riesgo_evolutiva, REG))):
        yy = y+i*(h+90); w = 900*c/base.costo_experta
        b += T(80, yy+34, n, 34, 700) + T(980, yy+34, f'{t["riesgo"]} {num(r, 3, g)}', 30, 600, MUT, "end")
        b += f'<path d="M80 {yy+52}H{80+w-10:.0f}a10 10 0 0 1 10 10V{yy+42+h}a10 10 0 0 1 -10 10H80Z" fill="{k}"/>' + T(80+w-28, yy+52+h/2+20, num(c, 2, g), 58, 700, "#fff", "end")
    return b

def f_umbral(g, y=0, gap=130):
    t = TX[g]; X = lambda v: 300+(v-.4)/.6*680; b = ""; fin = y+3*gap
    for v in (.4, .6, .8, 1.0): b += P(f"M{X(v):.0f} {y+10}V{fin}", LINE, 2, False) + T(X(v), fin+38, num(v, 1, g), 26, 400, MUT, "middle", lim=(56, 1010))
    b += P(f"M{X(.8):.0f} {y-6}V{fin}", EXP, 4, False, 'stroke-dasharray="10 8"') + T(X(.8), y-20, t["refe"], 26, 600, EXP, "middle")
    for i in range(3):
        d = pol[f"theta_P{i+1}"]; yy = y+gap*(i+.5)+5
        b += T(80, yy+4, t["sev"][i], 36, 700) + P(f"M{X(d.min()):.0f} {yy}H{X(d.max()):.0f}", "#7fc4bc", 16, False, 'stroke-linecap="round"')
        b += f'<circle cx="{X(d.mean()):.0f}" cy="{yy}" r="17" fill="{REG}" stroke="#fff" stroke-width="3"/>' + T(80, yy+40, num(d.mean(), 2, g), 32, 600, REG)
    return b

def f_err(g, y=0, gap=185):
    t = TX[g]; b = ""; e, v = err.loc["experta"], err.iloc[1]; k = 560/5
    for i, s in enumerate(("P1", "P2", "P3")):
        yy = y+i*gap; b += T(80, yy+66, t["sev"][i], 36, 700)
        for j, (q, c) in enumerate(((e[s], EXP), (v[s], REG))):
            w = max(q*k, 5); r = min(6, w/2)
            b += f'<path d="M300 {yy+j*62}H{300+w-r:.1f}a{r} {r} 0 0 1 {r} {r}V{yy+j*62+50-r}a{r} {r} 0 0 1 -{r} {r}H300Z" fill="{c}"/>' + T(300+w+14, yy+j*62+37, num(q, 2 if q < 1 else 1, g), 32, 700)
    return b + P(f"M300 {y-14}V{y+2*gap+126}", INK, 2, False)

def leyenda(g, y):
    t = TX[g]; x2 = 80+60+ImageFont.truetype(FUENTE, 100).getlength(t["exp"])*.3+40
    return R(80, y-22, 26, 26, EXP, 5) + T(118, y, t["exp"], 28, 500) + R(x2, y-22, 26, 26, REG, 5) + T(x2+38, y, t["evo"], 28, 500)

def f_pal(g, y=0, gap=112):
    t = TX[g]; v = [base.costo_experta, pal["solo_umbrales"], pal["sin_ajuste_cola"], pal["completa"]]; b = ""
    for i, (n, q) in enumerate(zip(t["pal"], v)):
        yy = y+i*gap; w = 470*q/v[0]
        b += T(80, yy+48, n, 29, 600) + f'<path d="M440 {yy}H{440+w-8:.0f}a8 8 0 0 1 8 8V{yy+64}a8 8 0 0 1 -8 8H440Z" fill="{EXP if i == 0 else REG}"/>' + T(440+w-18, yy+49, num(q, 2, g), 38, 700, "#fff", "end")
        if i: b += T(440+w+12, yy+47, f"−{100*(1-q/v[0]):.0f}%", 28, 700, REG, lim=(56, 1030))
    return b

def f_rob(g, y=0, gap=62):
    t = TX[g]; b = ""; k = 380/25
    for i, n in enumerate(t["rob"]):
        q = rob.iloc[i]; yy = y+i*gap; w = -q.dif_costo_pct*k; mal = q.dif_riesgo_pct > 1
        b += T(80, yy+32, n, 27, 700 if i == 0 else 400) + f'<path d="M530 {yy}H{530+w-6:.0f}a6 6 0 0 1 6 6V{yy+38}a6 6 0 0 1 -6 6H530Z" fill="{"#fff" if mal else REG}" stroke="{REG}" stroke-width="3" {"stroke-dasharray=" + chr(34) + "8 6" + chr(34) if mal else ""}/>' + T(530+w+12, yy+33, f"−{-q.dif_costo_pct:.0f}%", 28, 700)
    return b + R(80, y+len(rob)*gap+14, 34, 24, "#fff", 4, REG, 3, 'stroke-dasharray="7 5"') + T(128, y+len(rob)*gap+36, t["robr"], 25, 400, MUT)

def f_loop(g, y=0):
    t = TX[g]; b = ""
    for i, (h, s) in enumerate(t["loop"]):
        x = 80+i*236; b += R(x, y, 192, 210, CARD, 14, REG if i == 2 else LINE, 3)
        for j in range(4):
            on = i != 2 or j in (0, 3)
            for k_ in range(3):
                largo = ((3, 1, 2), (1, 3, 2), (2, 2, 3), (3, 2, 1))[j if i < 3 else (0, 3, 0, 3)[(j+k_) % 4]][k_]
                b += R(x+26+j*37, y+24+k_*17, 9*largo, 9, (REG if i < 3 or (j+k_) % 2 else "#7fc4bc") if on else LINE, 4)
        b += T(x+96, y+122, h, 28, 700, a="middle") + T(x+96, y+158, s, 23, 400, MUT, "middle")
        if i < 3: b += P(f"M{x+192} {y+105}H{x+224}", MUT, 3)
    return b + P(f"M884 {y+210}V{y+262}H176V{y+222}", MUT, 3) + T(530, y+300, t["rep"], 27, 600, MUT, "middle")

def f_pareto(g, y=0):
    t = TX[g]; X = lambda v: 160+(v-.5)/7.7*820; Y = lambda v: y+500-v/.6*480; b = ""
    a, bl = rd("ablacion_alpha_base.csv"), rd("baselines.csv"); gr = bl[bl.politica.str.startswith("Grilla")]; e = bl[bl.politica.str.startswith("Reactiva")].iloc[0]
    for v in (0, .2, .4, .6): b += P(f"M160 {Y(v):.0f}H980", LINE, 1.5, False) + T(146, Y(v)+9, num(v, 1, g), 24, 400, MUT, "end")
    for v in range(1, 9): b += T(X(v), y+538, str(v), 24, 400, MUT, "middle")
    for d, c in ((gr, EXP), (a, REG)):
        m, p = 9, []
        for u, w in sorted(zip(d.f1, d.f2)):
            if w < m: m = w; p.append(f"{X(u):.1f} {Y(w):.1f}")
        b += P("M" + "L".join(p), c, 5, False)
    for u, w in zip(pol.f1, pol.f2): b += f'<circle cx="{X(u):.1f}" cy="{Y(w):.1f}" r="7" fill="{REG}" stroke="#fff" stroke-width="2"/>'
    b += R(X(e.f1)-10, Y(e.f2)-10, 20, 20, INK, 3) + T(X(e.f1)+20, Y(e.f2)-14, t["exp"], 26, 700)
    b += T(X(2.05), Y(.27), t["pg"], 26, 700, EXP) + T(X(1.95)-20, Y(.115), t["evo"], 26, 700, REG, "end") + P(f"M{X(2.72):.0f} {Y(.092)+14:.0f}V{Y(.035):.0f}H{X(2.6):.0f}", REG, 2, False) + T(X(2.6)-8, Y(.035)+8, t["pc"], 22, 600, REG, "end")
    return b + T(570, y+584, t["px"], 26, 600, MUT, "middle") + T(80, y-12, t["py"], 26, 600, MUT)

def f_hv(g, y=0):
    t = TX[g]; d = rd("metricas_por_corrida.csv"); Y = lambda v: y+360-(v-.78)/.08*340; b = ""
    for v in (.78, .80, .82, .84, .86): b += P(f"M180 {Y(v):.0f}H980", LINE, 1.5, False) + T(166, Y(v)+9, num(v, 2, g), 24, 400, MUT, "end")
    b += P(f"M180 {Y(.7888):.0f}H980", EXP, 3, False, 'stroke-dasharray="10 8"') + T(976, Y(.7888)-10, t["hg"], 24, 600, EXP, "end")
    for i, p in enumerate((20, 60, 120)):
        x = 330+i*220; q = d[(d["pop"] == p) & (d.pc == .9) & (d.pm == .15) & (d.eta == 15)].hv.tolist(); assert len(q) == 15
        for j, v in enumerate(sorted(q)): b += f'<circle cx="{x+(j%5-2)*13}" cy="{Y(v):.1f}" r="7" fill="{REG}" fill-opacity=".45"/>'
        m = sum(q)/15; b += P(f"M{x-48} {Y(m):.1f}H{x+48}", INK, 5, False) + T(x+58, Y(m)+9, num(m, 3, g), 26, 700) + T(x, y+398, str(p), 28, 600, INK, "middle")
    return b + T(80, y-14, t["hy"], 26, 600, MUT) + T(580, y+440, t["hx"], 26, 600, MUT, "middle")

def f_bus(g, y=0):
    t = TX[g]; d = rd("robustez/comparacion_busquedas.csv"); q = d.groupby(["metodo", "evaluaciones"]).hv.mean(); b = ""
    X = lambda v: 180+v/3000*560; Y = lambda v: y+340-(v-.81)/.04*320
    for v in (.81, .82, .83, .84, .85): b += P(f"M180 {Y(v):.0f}H760", LINE, 1.5, False) + T(166, Y(v)+9, num(v, 2, g), 24, 400, MUT, "end")
    for v in (300, 600, 1200, 3000): b += T(X(v), y+380, f"{v:,}".replace(",", "." if g == "es" else ","), 24, 400, MUT, "middle")
    for m, c, n, dy in (("NSGA-II (60)", REG, t["be"], -8), ("Aleatoria", EXP, t["ba"], 24)):
        e = q[m]; b += P("M" + "L".join(f"{X(k):.1f} {Y(v):.1f}" for k, v in e.items()), c, 5, False)
        b += "".join(f'<circle cx="{X(k):.1f}" cy="{Y(v):.1f}" r="9" fill="{c}" stroke="#fff" stroke-width="2"/>' for k, v in e.items()) + T(X(3000)+24, Y(e[3000])+9+dy, n, 25, 700, c)
    v = q["Grilla"][3000]; b += R(X(3000)-9, Y(v)-9, 18, 18, INK, 3) + T(X(3000)+24, Y(v)+7, t["bg"], 25, 700)
    return b + T(80, y-14, t["hy"], 26, 600, MUT) + T(470, y+422, t["bx"], 26, 600, MUT, "middle")

FIG = {"fig1_routing": (430, lambda g: f_ruta(g, 15)), "fig2_search": (330, lambda g: f_loop(g, 10)),
       "fig3_tradeoff": (640, lambda g: f_pareto(g, 45)), "fig4_thresholds": (490, lambda g: f_umbral(g, 50)),
       "fig5_silent_errors": (560, lambda g: leyenda(g, 40) + f_err(g, 80, 165)), "fig6_levers": (440, lambda g: f_pal(g, 10)),
       "fig7_robustness": (680, lambda g: T(80, 36, TX[g]["robt"], 28, 700) + f_rob(g, 60)), "fig8_population": (510, lambda g: f_hv(g, 50)), "fig9_search_methods": (490, lambda g: f_bus(g, 50))}

DEF = '<defs><marker id="m" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" refX="11" refY="8" orient="auto"><path d="M0 0L14 8L0 16Z" fill="context-stroke"/></marker></defs>'
def chrome(*a):
    with tempfile.TemporaryDirectory() as d: subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}", *a], capture_output=True, check=True)

def figura(a):
    g, n = a; h, f = FIG[n]; p = os.path.join(OUT, f"{n}_{g}"); w = 1060
    open(p+".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Inter, Arial, sans-serif">{DEF}<rect width="{w}" height="{h}" fill="#fff"/>{f(g)}</svg>')
    open(p+".html", "w").write(f'<meta charset="utf-8"><body style="margin:0">{open(p+".svg").read()}')
    chrome("--force-device-scale-factor=2", f"--window-size={w},{h}", f"--screenshot={os.path.abspath(p)}.png", "file://"+os.path.abspath(p+".html")); os.remove(p+".html")

# ---------- carrusel ----------
def cab(k, t, z=66): return T(80, 110, k.upper(), 26, 700, REG) + T(80, 200, t, z, 700, lh=1.16)
def nota(y, s, h=None, c=REG):
    n = s.count("|")+1; h = h or 44+n*42
    return R(80, y, 900, h, CARD, 10, LINE) + R(80, y, 8, h, c, 0) + T(116, y+52, s, 31, 400)
def carrusel():
    g = "es"; S = []; t = TX[g]
    c = R(80, 90, 480, 56, "none", 28, "#5eead4", 2) + T(320, 127, "GOBIERNO DE IA · FINOPS", 25, 700, "#5eead4", "middle")
    c += T(80, 260, "¿Cuándo debe la IA|pasarle el caso|a una persona?", 88, 700, "#fff", lh=1.14)
    c += T(80, 585, "Una regla por severidad bajó 19% el costo|por ticket en nuestra simulación.", 41, 500, "#cbd5e1")
    c += chip(90, 790, 2.1, "#60a5fa") + per(760, 790, 2.1, "#fb923c") + doc(465, 825, 1.3, "#0b1f3a") + P("M330 890H452", "#fff", 5) + P("M606 890H740", "#fff", 5) + T(195, 1050, "IA", 34, 700, "#fff", "middle") + T(865, 1050, "Persona", 34, 700, "#fff", "middle")
    S.append((1, c + T(80, 1210, "Reglas encontradas con un algoritmo evolutivo", 32, 600, "#5eead4")))
    b = cab("El problema", "Un solo umbral trata|igual lo que no es igual")
    for x, h, q, k in ((80, "Contraseña|olvidada", "Un error molesta", LINE), (550, "Sistema crítico|caído", "Un error cuesta caro", PER)):
        b += R(x, 390, 430, 330, CARD, 16, k, 3) + doc(x+30, 420, .9) + T(x+30, 580, h, 42, 700, lh=1.15) + T(x+30, 685, q, 31, 400, MUT) + P(f"M{x+215} 720V806", MUT, 4)
    S.append((0, b + R(80, 820, 900, 140, REGT, 16, REG, 3) + T(530, 905, "¿Confianza de la IA mayor que 0,80?", 42, 700, a="middle") + nota(1030, "El umbral es el puntaje mínimo que exigimos|para que la IA intente resolver sin ayuda.")))
    b = cab("El dilema", "Se puede fallar|por los dos lados")
    b += R(80, 370, 900, 350, IAT, 16) + T(120, 440, "Derivar muy poco", 44, 700) + chip(120, 480, 1.05)
    for i in range(5): b += doc(290+i*125, 480, 1.05, INK, DUDA if i == 3 else OK)
    b += T(120, 640, "La IA cierra un caso mal resuelto y nadie lo|nota. Es un error silencioso.", 33)
    b += R(80, 760, 900, 350, PERT, 16) + T(120, 830, "Derivar demasiado", 44, 700)
    for i in range(6): b += doc(120+i*108, 870, 1.0)
    S.append((0, b + P("M768 920H820", PER) + per(836, 868, 1.05) + T(120, 1030, "Se forma cola, se vencen los plazos|y sube el costo.", 33) + T(80, 1175, "Dibujo ilustrativo, no a escala.", 26, 400, MUT)))
    b = cab("Qué cambia", "De un número fijado a|mano a una curva") + R(560, 350, 420, 640, REGT, 16)
    b += T(80, 415, "Umbral manual", 36, 700, EXP) + T(590, 415, "Reglas evolutivas", 36, 700, REG)
    for i, (h, u, v) in enumerate((("Cómo se fija", "Juicio, guías o|prueba y error", "3.000 reglas|simuladas por corrida"), ("Qué considera", "La confianza|del modelo", "Severidad, cola,|reintentos y plazos"), ("Qué entrega", "Un número", "Una curva de costo|y riesgo para elegir"))):
        yy = 470+i*175; b += P(f"M80 {yy}H980", LINE, 2, False) + T(80, yy+42, h, 26, 600, MUT) + T(80, yy+90, u, 34) + T(590, yy+90, v, 34, 600)
    S.append((0, b + nota(1050, "Derivar según el riesgo no es nuevo. Lo distinto es|buscar la regla completa y ver qué cuesta cada opción.")))
    b = cab("El experimento", "Simulamos una mesa de|ayuda completa") + G(0, 365, 1, f_ruta(g))
    b += T(80, 850, "La IA se equivoca y confía de más en sí misma.", 35, 600) + T(80, 900, "El usuario detecta 60% de sus errores.", 35, 600)
    S.append((0, b + nota(1010, "Datos sintéticos. Los supuestos (costos, plazos,|errores) son nuestros, no de una empresa real.")))
    b = cab("El método", "Un algoritmo evolutivo|buscó mejores reglas") + f_loop(g, 370)
    b += T(80, 765, "Cada regla tiene 3 palancas por severidad:", 35, 700)
    for i, s in enumerate(("Confianza mínima para intentar", "Ajuste cuando crece la cola humana", "Número máximo de intentos")):
        b += R(80, 800+i*82, 58, 58, REG, 29) + T(109, 841+i*82, str(i+1), 32, 700, "#fff", "middle") + T(162, 841+i*82, s, 34)
    S.append((0, b + nota(1070, "NSGA-II minimiza costo y riesgo a la vez, y exige|95% de los tickets críticos dentro del plazo.")))
    b = cab("Por qué evolutivo", "¿Por qué no bastaba|una fórmula?")
    for i, (h, q) in enumerate((("Dos metas que chocan", "Bajar el costo puede subir el riesgo. Se|necesitan varias respuestas, no una."), ("Las colas no caben en una fórmula", "Cada regla cambia la espera y las multas.|Hay que simularla para saber."), ("Aprende de lo que ya probó", "Con 1.200 reglas igualó la curva que la|búsqueda al azar logró con 3.000."))):
        b += R(80, 350+i*220, 900, 196, CARD, 14, LINE) + T(116, 478+i*220, str(i+1), 76, 700, REG) + T(200, 412+i*220, h, 36, 700) + T(200, 464+i*220, q, 32, 400, MUT)
    S.append((0, b + nota(1035, "Seamos justos: la mayor parte de la mejora viene de|separar por severidad. El algoritmo suma una ventaja|moderada y lo hace con menos simulaciones.")))
    b = cab("El resultado", "19% menos costo,|sin subir el riesgo") + T(80, 365, "Costo simulado por ticket: IA, personas y multas", 32, 400, MUT) + f_costo(g, 425, 150)
    S.append((0, b + nota(930, "Promedio de 15 corridas, medido en 30 escenarios|nuevos. Riesgo: errores silenciosos ponderados por|severidad. No es un pronóstico de ahorro.") + T(80, 1190, "Regla experta: umbral 0,80 que baja cuando crece la cola.", 28, 400, MUT)))
    b = cab("La regla aprendida", "Más exigente donde un|error hace más daño") + T(80, 365, t["umb"], 32, 400, MUT) + f_umbral(g, 460, 170) + T(80, 1055, t["rango"], 28, 400, MUT)
    S.append((0, b + nota(1100, "El puntaje es sintético: 0,94 no significa|94% de aciertos.")))
    b = cab("El intercambio", "10 veces menos errores|en lo crítico") + T(80, 365, t["errt"], 32, 400, MUT) + leyenda(g, 425) + f_err(g, 480, 180)
    S.append((0, b + nota(1040, "El total sube de 3,6 a 6,0 por cada 100 tickets:|la regla acepta más errores leves para evitar|los graves. Esa decisión es del negocio.", c=PER)))
    b = cab("La prueba", "¿Y si nuestros supuestos|están mal?") + T(80, 365, t["robt"], 32, 400, MUT) + f_rob(g, 410, 66)
    S.append((0, b + nota(1085, "Con más demanda la mejora cae a la mitad,|y 3 de las 15 reglas salen más caras.", c=PER)))
    b = cab("Para tu comité de IA", "El umbral es una|decisión de negocio")
    for i, (h, s) in enumerate((("¿Quién es dueño del umbral?", "Con registro de cambios y fecha de revisión."), ("¿Cuánto cuesta un caso bien resuelto?", "No solo la llamada a la IA."), ("¿Quién audita lo que la IA cierra?", "Una muestra por severidad."))):
        b += R(80, 370+i*200, 900, 172, CARD, 14, LINE) + T(120, 480+i*200, str(i+1), 76, 700, REG) + T(200, 445+i*200, h, 38, 700) + T(200, 498+i*200, s, 32, 400, MUT)
    S.append((0, b + T(80, 1050, "¿Quién decide hoy ese umbral en tu organización?", 35, 700) + T(80, 1120, "Código y artículo: enlaces en la publicación.", 31, 400, MUT)))
    c = R(80, 90, 230, 56, "none", 28, "#5eead4", 2) + T(195, 127, "IN ENGLISH", 25, 700, "#5eead4", "middle") + T(80, 250, "When should AI hand|the case to a person?", 74, 700, "#fff", lh=1.16)
    for i, (a_, s) in enumerate((("−19%", "simulated cost per ticket with evolved rules,|no increase in severity-weighted risk"), ("10x", "fewer silent errors on critical tickets,|but more on low-severity ones"), ("0.94 / 0.79 / 0.46", "minimum confidence score for critical,|medium and low severity"))):
        c += T(80, 480+i*205, a_, 66, 700, "#5eead4") + T(80, 535+i*205, s, 34, 400, "#fff")
    S.append((1, c + T(80, 1120, "Synthetic data. Not a savings forecast.", 30, 600, "#cbd5e1") + T(80, 1225, "G. Villayzán, A. Molina, B. Campos · MSc in AI, UAI", 24, 400, "#94a3b8")))
    n = len(S); h = "".join(f'<svg viewBox="0 0 1060 1325" width="1080" height="1350" style="display:block;break-after:{"auto" if i == n-1 else "page"}">{DEF}<rect width="1060" height="1330" fill="{NAVY if k else BG}"/>{b}{T(980, 1280, f"{i+1}/{n}", 26, 600, "#cbd5e1" if k else MUT, "end")}</svg>' for i, (k, b) in enumerate(S))
    p = os.path.abspath(os.path.join(OUT, "c.html")); raw = p.replace("c.html", "raw.pdf")
    open(p, "w").write(f'<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>¿Cuándo debe la IA pasarle el caso a una persona?</title><style>@page{{size:1080px 1350px;margin:0}}body{{margin:0;font-family:Inter;-webkit-print-color-adjust:exact}}</style>{h}')
    chrome("--no-pdf-header-footer", f"--print-to-pdf={raw}", "file://"+p); d = pymupdf.open(raw); assert len(d) == n
    for q in d: q.set_cropbox(pymupdf.Rect(0, 0, 810, 1012))
    d.save(os.path.join(OUT, "carrusel_linkedin.pdf"), garbage=3, deflate=True); os.remove(p); os.remove(raw)

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as e: list(e.map(figura, [(g, n) for g in TX for n in FIG]))
    carrusel()
    print("Texto fuera de margen:", sorted(set(AVISOS)) or "ninguno")
