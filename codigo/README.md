# Código y reproducción

| Archivo | Contenido |
|---|---|
| `Trabajo_Final_Escalamiento_HumanoIA.ipynb` | Notebook autocontenido y ejecutado: simulador, NSGA-II, 135 corridas, referencias, pruebas estadísticas y figuras del informe del curso |
| `analisis_robustez.py` | Análisis añadidos para el artículo: escenarios nuevos, cambio de supuestos, aporte de cada ajuste y errores por severidad. Usa el simulador del notebook |
| `comparacion_busquedas.py` | Compara NSGA-II con búsqueda aleatoria y con una grilla por severidad, con el mismo presupuesto |
| `figuras.py` | Genera las figuras del artículo y el carrusel a partir de los CSV |
| `resultados/` | Tablas y figuras del notebook |
| `resultados/robustez/` | Tablas de `analisis_robustez.py` y `comparacion_busquedas.py` |

## Cómo ejecutarlo

Python 3.12 o superior.

```bash
cd codigo
pip install -r requirements.txt
jupyter notebook Trabajo_Final_Escalamiento_HumanoIA.ipynb   # MODO = "rapido" (unos 3 min) o "completo" (45 a 60 min)
python analisis_robustez.py                                  # unos 4 min con 4 núcleos
python comparacion_busquedas.py                              # unos 25 min con 4 núcleos
```

`MODO = "completo"` sobrescribe `resultados/`; `"rapido"` escribe en `resultados_rapido/`.

Para `figuras.py` se necesitan además Google Chrome, la fuente Inter, `pillow` y `pymupdf`:

```bash
python figuras.py resultados salida_figuras
```

## Relación entre el notebook y el artículo

El notebook reporta el costo en los 10 escenarios de selección (3,41 frente a 2,71, 20% menos). El artículo usa 30 escenarios nuevos (3,40 frente a 2,75, 19% menos), que dan una estimación más limpia.

El notebook también destaca la política "rodilla", otra solución con menor costo (2,33) y mayor riesgo (0,119). El artículo no la usa, para no mezclarla con el resultado a riesgo controlado.

## Licencia

MIT. Ver [LICENSE](../LICENSE).

---

# Code and reproduction

The notebook contains the full experiment (simulator, NSGA-II, 135 runs, baselines and statistical tests). `analisis_robustez.py` adds the analyses reported in the article: new scenarios, changed assumptions, contribution of each setting and errors by severity. `comparacion_busquedas.py` compares NSGA-II with random search and a grid under the same budget. `figuras.py` draws the article figures. Code comments and column names are in Spanish.

The notebook reports cost on the 10 selection scenarios (3.41 against 2.71, 20% lower). The article uses 30 new scenarios (3.40 against 2.75, 19% lower), which give a cleaner estimate. Released under the MIT license.
