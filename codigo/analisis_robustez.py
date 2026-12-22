"""Análisis complementarios del artículo. Reutiliza el simulador y NSGA-II del notebook (no los duplica).

1. Repite las 15 corridas de referencia y comprueba que reproducen resultados/corridas.csv.
2. En cada corrida elige la política más barata con riesgo <= regla experta y la guarda.
3. La evalúa en 30 escenarios nuevos (semillas 20000-20029), que no se usaron ni para buscar ni para elegir.
4. Cambia los supuestos del escenario, sin volver a optimizar, y mide si la mejora se mantiene.
5. Quita palancas (ajuste por cola, reintentos) para ver cuál aporta la mejora.
6. Desglosa los errores silenciosos por severidad.

Uso, desde la carpeta codigo/:  python analisis_robustez.py
"""
import json, os
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "resultados", "robustez")
EXPERTA = [0.80, -0.20, 1] * 3
N = {}


def cargar():
    """Ejecuta solo las celdas de definiciones del notebook."""
    if N:
        return N
    nb = json.load(open(os.path.join(AQUI, "Trabajo_Final_Escalamiento_HumanoIA.ipynb"), encoding="utf-8"))
    N["__name__"] = "definiciones"
    corte = {4: "pd.DataFrame([vars(ESC)])", 6: "# Prueba rápida", 8: "bl = baselines", 10: "# Una corrida de ejemplo"}
    for i in (2, 4, 6, 8, 10):
        codigo = "".join(nb["cells"][i]["source"])
        if i in corte:
            codigo = codigo.split(corte[i])[0]
        exec(compile(codigo, f"celda_{i}", "exec"), N)
    return N


def corrida(semilla):
    n = cargar()
    o = n["correr"](dict(pop=60, pc=0.9, pm=0.15, eta=15, semilla=semilla, nfe_total=3000))
    return semilla, o["hv_test"], o["F"], o["X"]


def medir(x, esc, semillas):
    n = cargar()
    d = [n["simular"](x, esc, n["generar_sorteos"](esc, s), detalle=True) for s in semillas]
    return {k: float(np.mean([q[k] for q in d])) for k in d[0]}


def variante(x, tipo):
    """Versiones simplificadas de una política para ver qué palanca aporta la mejora."""
    y = np.array(x, dtype=float)
    if tipo in ("sin_ajuste_cola", "solo_umbrales"):
        y[1::3] = 0.0
    if tipo == "solo_umbrales":
        y[2::3] = 1
    return y


def errores_por_severidad(x, esc, semillas):
    """Errores silenciosos por cada 100 tickets, según severidad (se aísla cada peso)."""
    from dataclasses import replace
    return [100 * medir(x, replace(esc, w_err=tuple(float(i == j) for j in range(3))), semillas)["f2"] for i in range(3)]


def main():
    n = cargar(); os.makedirs(SALIDA, exist_ok=True); esc = n["ESC"]
    eps = medir(EXPERTA, esc, range(9000, 9010))["f2"]
    runs = Parallel(n_jobs=-1)(delayed(corrida)(s) for s in range(1, 16))
    ref = pd.read_csv(os.path.join(AQUI, "resultados", "corridas.csv"))
    ref = ref[ref.factor == "base"].set_index("semilla").hv_test
    print("Diferencia máxima de HV frente a corridas.csv:", max(abs(h - ref[s]) for s, h, _, _ in runs))
    filas, X = [], []
    for s, hv, F, P in runs:
        ok = np.where(F[:, 1] <= eps)[0]; k = ok[np.argmin(F[ok, 0])]
        t, a, r = n["decodificar"](P[k]); X.append(P[k])
        filas.append(dict(semilla=s, f1=F[k, 0], f2=F[k, 1], **{f"theta_P{i+1}": t[i] for i in range(3)},
                          **{f"alpha_P{i+1}": a[i] for i in range(3)}, **{f"intentos_P{i+1}": r[i] for i in range(3)}))
    pol = pd.DataFrame(filas)

    # Mejor umbral único con riesgo <= experta, elegido en los mismos 10 escenarios de test
    bl = pd.read_csv(os.path.join(AQUI, "resultados", "baselines.csv"))
    g = bl[bl.politica.str.startswith("Grilla") & (bl.f2 <= eps)].sort_values("f1").iloc[0]
    th, r = float(g.politica.split("theta=")[1].split()[0]), int(g.politica.split("r=")[1])
    unico = [th, 0, r] * 3

    E = n["Escenario"]
    casos = {"Base": E(), "Costo humano 3 (6:1)": E(c_hum=3.0), "Costo humano 12 (24:1)": E(c_hum=12.0),
             "Detección de errores 40%": E(p_deteccion=0.40), "Detección de errores 80%": E(p_deteccion=0.80),
             "Sobreconfianza doble": E(brecha=(0.20, 0.10, 0.06)), "Pesos de error 5/2/1": E(w_err=(5.0, 2.0, 1.0)),
             "Demanda -20%": E(lam=16.0), "Demanda +20%": E(lam=24.0)}
    nuevas = range(20000, 20030)
    tareas = [(c, "experta", EXPERTA) for c in casos] + [(c, "umbral_unico", unico) for c in casos] + \
             [(c, f"evolutiva_{i+1}", x) for c in casos for i, x in enumerate(X)]
    m = Parallel(n_jobs=-1)(delayed(medir)(x, casos[c], nuevas) for c, _, x in tareas)
    det = pd.DataFrame([dict(caso=c, politica=p, **d) for (c, p, _), d in zip(tareas, m)])
    det.to_csv(os.path.join(SALIDA, "robustez_detalle.csv"), index=False)
    res = []
    for c in casos:
        d = det[det.caso == c].set_index("politica"); e, u = d.loc["experta"], d.loc["umbral_unico"]
        v = d[d.index.str.startswith("evolutiva")]
        res.append(dict(caso=c, costo_experta=e.f1, riesgo_experta=e.f2, costo_unico=u.f1, riesgo_unico=u.f2,
                        costo_evolutiva=v.f1.mean(), costo_evolutiva_de=v.f1.std(), riesgo_evolutiva=v.f2.mean(),
                        dif_costo_pct=100 * (v.f1.mean() / e.f1 - 1), dif_riesgo_pct=100 * (v.f2.mean() / e.f2 - 1),
                        corridas_mas_baratas=int((v.f1 < e.f1).sum()), corridas_riesgo_no_mayor=int((v.f2 <= e.f2).sum()),
                        min_sla_p1=v.cumpl_p1.min()))
    b = det[(det.caso == "Base") & det.politica.str.startswith("evolutiva")].reset_index(drop=True)
    for k in ("f1", "f2", "cumpl_p1", "tasa_escalamiento", "tasa_error_silencioso", "pct_llegadas_con_cola"):
        pol[f"nuevos_{k}"] = b[k]
    pol.to_csv(os.path.join(SALIDA, "politicas_riesgo_controlado.csv"), index=False)
    pd.DataFrame(res).to_csv(os.path.join(SALIDA, "robustez_resumen.csv"), index=False)
    tipos = ("completa", "sin_ajuste_cola", "solo_umbrales")
    v = Parallel(n_jobs=-1)(delayed(medir)(variante(x, t), esc, nuevas) for t in tipos for x in X)
    v = pd.DataFrame([dict(variante=t, corrida=i + 1, **d) for (t, i), d in zip([(t, i) for t in tipos for i in range(15)], v)])
    v.to_csv(os.path.join(SALIDA, "aporte_palancas.csv"), index=False)
    es = Parallel(n_jobs=-1)(delayed(errores_por_severidad)(x, esc, nuevas) for x in [EXPERTA] + X)
    es = pd.DataFrame([dict(politica="experta", P1=es[0][0], P2=es[0][1], P3=es[0][2]),
                       dict(zip(("politica", "P1", "P2", "P3"), ["evolutiva (media de 15)", *np.mean(es[1:], axis=0)]))])
    es.to_csv(os.path.join(SALIDA, "errores_por_severidad.csv"), index=False)

    pd.set_option("display.width", 250, "display.max_columns", 40)
    print("Mejor umbral único con riesgo <= experta:", unico[0], "con", unico[2], "intentos")
    print(pol.round(3).to_string()); print(pd.DataFrame(res).round(3).to_string())
    print(v.groupby("variante")[["f1", "f2", "cumpl_p1", "tasa_escalamiento", "pct_llegadas_con_cola"]].mean().round(4)); print(es.round(3))


if __name__ == "__main__":
    main()
