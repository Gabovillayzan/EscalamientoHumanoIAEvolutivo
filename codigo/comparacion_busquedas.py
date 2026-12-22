"""¿Aporta algo el algoritmo evolutivo frente a buscar de forma más simple?

Compara cuatro búsquedas con el mismo presupuesto (3.000 evaluaciones), los mismos escenarios de búsqueda,
las mismas 15 semillas y la misma retención (todas las reglas no dominadas que cada una evaluó):

- NSGA-II con población 60 (configuración de referencia) y con población 120 (la mejor del experimento).
- Aleatoria: 3.000 reglas repartidas en los 9 parámetros (hipercubo latino), con las mismas 2 reglas iniciales.
- Grilla: 10 x 10 x 10 umbrales por severidad y 1, 2 o 3 intentos comunes, sin ajuste por cola.

También mide qué encuentran NSGA-II y la aleatoria con solo las primeras 300, 600 y 1.200 evaluaciones.
Uso, desde la carpeta codigo/:  python comparacion_busquedas.py   (unos 20 min con 4 núcleos)
"""
import itertools, os
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import wilcoxon
from analisis_robustez import EXPERTA, SALIDA, cargar, medir

METODOS = ("NSGA-II (60)", "NSGA-II (120)", "Aleatoria", "Grilla")


def candidatas(metodo, semilla):
    n = cargar(); p = n["ProblemaEscalamiento"](n["ESC"], [])
    if metodo == "Aleatoria":
        X = n["muestreo_lhs"](2998, p.xl, p.xu, np.random.default_rng(semilla))
        return np.vstack([X, [0.70, 0, 1] * 3, [0.85, 0, 1] * 3])
    niveles = np.linspace(0.40, 0.99, 10)
    return np.array([[a, 0, r, b, 0, r, c, 0, r] for a, b, c, r in itertools.product(niveles, niveles, niveles, (1, 2, 3))])


def evaluadas(metodo, semilla):
    """Devuelve las 3.000 reglas y sus resultados (costo, riesgo, cumplimiento crítico), en orden de evaluación."""
    n = cargar(); esc = n["ESC"]
    if metodo.startswith("NSGA"):
        X, R = [], []
        Base = n["ProblemaEscalamiento"]

        class ConArchivo(Base):
            def _evaluate(self, x, out, *a, **k):
                Base._evaluate(self, x, out, *a, **k)
                X.append(np.array(x)); R.append([*out["F"], n["UMBRAL_SLA_P1"] - out["G"][0]])
        ConArchivo.__init__ = lambda self, e, s: Base.__init__(self, e, s)
        espacio = dict(n, ProblemaEscalamiento=ConArchivo)
        correr = type(n["correr"])(n["correr"].__code__, espacio, "correr", n["correr"].__defaults__)
        correr(dict(pop=int(metodo[9:-1]), pc=0.9, pm=0.15, eta=15, semilla=semilla, nfe_total=3000))
        return np.array(X), np.array(R)
    X = candidatas(metodo, semilla)
    S = [n["generar_sorteos"](esc, semilla * 100 + k) for k in range(3)]
    return X, np.array([n["evaluar"](x, esc, S) for x in X])


def buscar(metodo, semilla, eps):
    n = cargar(); esc = n["ESC"]; X0, R0 = evaluadas(metodo, semilla); filas = []
    T = [n["generar_sorteos"](esc, s) for s in n["SEMILLAS_TEST"]]
    for nfe in ((3000,) if metodo == "Grilla" else (300, 600, 1200, 3000)):
        X, R = X0[:nfe], R0[:nfe]; ok = R[:, 2] >= n["UMBRAL_SLA_P1"]
        _, X = n["frente_no_dominado"](R[ok][:, :2], X[ok])
        R = np.array([n["evaluar"](x, esc, T) for x in X]); ok = R[:, 2] >= n["UMBRAL_SLA_P1"]
        F, X = n["frente_no_dominado"](R[ok][:, :2], X[ok])
        f = dict(metodo=metodo, semilla=semilla, evaluaciones=nfe, hv=n["hipervolumen"](F), n_frente=len(F))
        k = np.where(F[:, 1] <= eps)[0]
        if len(k):
            k = k[np.argmin(F[k, 0])]; m = medir(X[k], esc, range(20000, 20030))
            f.update(costo_seleccion=F[k, 0], costo_nuevos=m["f1"], riesgo_nuevos=m["f2"])
        filas.append(f)
    return filas


def main():
    esc = cargar()["ESC"]; eps = medir(EXPERTA, esc, range(9000, 9010))["f2"]
    r = Parallel(n_jobs=-1)(delayed(buscar)(m, s, eps) for s in range(1, 16) for m in METODOS)
    d = pd.DataFrame([f for g in r for f in g])
    d.to_csv(os.path.join(SALIDA, "comparacion_busquedas.csv"), index=False)
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(d.groupby(["evaluaciones", "metodo"])[["hv", "costo_nuevos", "riesgo_nuevos"]].agg(["mean", "std", "count"]).round(4).to_string())
    for nfe in (300, 600, 1200, 3000):
        a = d[d.evaluaciones == nfe].pivot(index="semilla", columns="metodo")
        for e in METODOS[:2]:
            for m in METODOS[2:]:
                if m in a["hv"]:
                    for k, signo in (("hv", 1), ("costo_nuevos", -1)):
                        x = signo * (a[k][e] - a[k][m]).dropna()
                        print(nfe, e, "vs", m, k, f"mejor NSGA-II en {int((x > 0).sum())} de {len(x)}, p = {wilcoxon(x).pvalue:.4f}")


if __name__ == "__main__":
    main()
