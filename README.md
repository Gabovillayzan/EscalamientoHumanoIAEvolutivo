<a id="espanol"></a>

**Español** | [English](#english) | [Código y reproducción / Code](codigo/README.md)

# ¿Cuándo debe un agente de IA pasarle el caso a una persona? Reglas de derivación evolutivas para una mesa de ayuda congestionada

**Gabriel Villayzán, Adolfo Molina y Bastian Campos**\
Magíster en Inteligencia Artificial, Universidad Adolfo Ibáñez, Chile · Contacto: gvillayzan@alumnos.uai.cl

## Resumen ejecutivo

Un agente de IA en la primera línea de una mesa de ayuda tiene que decidir, ticket por ticket, si intenta resolver o si pasa el caso a un especialista. Una forma simple de decidirlo es usar un solo umbral de confianza para todos los tickets. Simulamos una mesa de ayuda con capacidad humana limitada y buscamos mejores reglas con un algoritmo evolutivo.

- **Resultado.** Las reglas que distinguen por severidad bajaron 19% el costo simulado por ticket (de 3,40 a 2,75) frente a una regla experta, sin subir el riesgo ponderado por severidad. Lo medimos en 30 escenarios que no se usaron para buscar ni para elegir las reglas.
- **Cómo.** Las reglas exigen más confianza donde un error hace más daño: cerca de 0,94 en tickets críticos, 0,79 en los medios y 0,46 en los de severidad baja.
- **Por qué evolutivo.** El costo y el riesgo tiran en sentidos opuestos, y las colas solo se pueden evaluar simulando. Una búsqueda evolutiva maneja ambas cosas y entrega un menú de opciones en lugar de un número. Con el mismo presupuesto superó a la búsqueda aleatoria y a una grilla manual, por un margen moderado.
- **Intercambio.** Los errores silenciosos en tickets críticos bajan unas diez veces, pero el total sube de 3,6 a 6,0 por cada 100 tickets, porque las reglas aceptan más errores en los tickets de severidad baja.
- **Límites.** Todos los datos son sintéticos. La mejora cae a la mitad si la demanda crece 20%. Es evidencia sobre la forma de una buena regla, no un pronóstico de ahorro.

## El problema: dos formas de equivocarse

Si el agente deriva muy poco, algunos de sus errores no se detectan. El ticket se cierra, el usuario se queda con una mala respuesta y nadie lo sabe. Los llamamos *errores silenciosos*.

Si deriva demasiado, los especialistas se vuelven el cuello de botella. En nuestro escenario, enviar todos los tickets a personas exigiría cerca de 1,38 veces su capacidad. La cola crece y se incumplen los plazos.

Derivar según el riesgo y la capacidad humana no es una idea nueva. La literatura sobre *learning to defer* (aprender a ceder la decisión) estudia cuándo un modelo debe pasarle una decisión a un experto, incluso con expertos de carga limitada [1] y colas de revisores humanos [2, 3]. Nuestro aporte es aplicado: usamos un método de optimización conocido para buscar reglas que un gerente de operaciones pueda leer, en un simulador que combina severidad, plazos, reintentos y errores no detectados.

## Por qué un algoritmo evolutivo

### Cómo se suelen fijar los umbrales

Las guías prácticas sugieren rangos de confianza según el tipo de tema [4], o una fórmula: derivar cuando el costo esperado de un error supera el costo de preguntarle a una persona [5]. La fórmula es un buen punto de partida y la recomendamos para casos simples. Sin embargo, decide un ticket a la vez, y la cola conecta a todos los tickets: cada caso enviado a una persona retrasa al siguiente.

| | Umbral fijado a mano o con fórmula | Reglas evolutivas (este trabajo) |
|---|---|---|
| Cómo se fija | Juicio, guía o relación de costos | 3.000 reglas simuladas por corrida |
| Qué considera | La confianza y, en el mejor caso, el costo de un error | Severidad, cola, reintentos y plazos en conjunto |
| Qué entrega | Un valor | Una curva de opciones de costo y riesgo |
| Qué necesita | Pocos datos, minutos de trabajo | Un simulador con supuestos creíbles |

### Por qué este problema se presta a la evolución

- **Dos metas en conflicto.** No existe una única regla óptima. Una población de reglas puede cubrir toda la curva de costo y riesgo en una sola corrida.
- **Sin fórmula ni gradiente útil.** Las multas se activan al vencer un plazo y las colas reaccionan a cada decisión. El algoritmo solo necesita simular una regla y comparar el resultado.
- **Ajustes que interactúan.** Todas las severidades compiten por los mismos seis especialistas, así que afinar cada umbral por separado puede engañar.
- **Resultado legible.** Se obtienen nueve números que un comité puede revisar, no un modelo de caja negra.

Además es barato de ejecutar: unos 70 segundos por corrida en un núcleo de CPU, sin GPU y sin llamadas a un modelo de lenguaje.

### Qué hay publicado

Los algoritmos evolutivos están bien establecidos para el costo de infraestructura, por ejemplo para asignar servicios en la nube a máquinas [6]. Bajo la etiqueta FinOps son mucho menos comunes. El 22 de diciembre de 2026 buscamos en títulos y resúmenes de OpenAlex, un índice abierto de investigación. Unos 600 trabajos mencionan FinOps. Solo nueve de ellos coincidían además con *evolutionary*, *genetic*, *NSGA-II* o *bio-inspired*. Tras leer títulos y resúmenes, cinco eran pertinentes, y los cinco tratan de infraestructura en la nube. Uno de ellos usa NSGA-II solo como referencia y reporta un método especializado mucho más rápido [7].

Los estudios más cercanos vienen de otros campos. NSGA-II se ha usado para ajustar umbrales que reparten consultas entre modelos de lenguaje [8] y para optimizar los traspasos entre personas y recursos de un proceso de negocio [9]. Montanari y coautores controlan una cola de IA y humanos con aprendizaje en línea, sin evolución [10].

No encontramos un estudio que use un algoritmo evolutivo para decidir cuándo un agente de IA debe pasarle el caso a una persona y que además cuente los errores no detectados. Fue una búsqueda rápida en un índice, más búsquedas web, no una revisión sistemática. Por eso lo presentamos como un espacio que vale la pena explorar y no como prueba de ser los primeros.

## La mesa de ayuda simulada

![Los tickets llegan a una regla que los envía al agente de IA o a seis especialistas.](figuras/fig1_routing_es.png)

***Figura 1.** Recorrido de un ticket. La regla de derivación compara el puntaje de confianza del agente con un umbral. Los tickets que no lo superan, y los que el agente no logra resolver, pasan a la cola de los especialistas.*

Construimos un simulador de eventos discretos, un programa que reproduce en orden cada llegada, cada intento y cada cola. Sus supuestos principales son:

| Componente | Supuesto |
|---|---|
| Demanda | 2.000 tickets por escenario, 20 por hora, llegadas aleatorias (Poisson) |
| Mezcla de severidad | 15% críticos, 35% medios, 50% bajos |
| Agente de IA | 6 minutos por intento; su puntaje de confianza supera al acierto real en 0,10, 0,05 y 0,03 (crítico, medio, bajo) |
| Detección de errores | El usuario detecta 60% de los errores del agente; el resto son silenciosos |
| Especialistas | 6 personas, una cola ordenada por severidad |
| Plazos (SLA) | 2, 8 y 24 horas, con multas de 40, 12 y 4 unidades de costo |
| Costos unitarios | 0,5 por intento de IA y 6 por ticket atendido por una persona |
| Daño de un error silencioso | Pesos de 10, 3 y 1 |

Estos valores son supuestos, no mediciones de una operación real. La relación de costo de 12 a 1 compara una atención humana con un intento de IA, no con un caso resuelto.

### Cómo es una regla

Cada regla tiene tres ajustes por severidad, nueve números en total:

- **Umbral** (θ): el puntaje mínimo de confianza que necesita el agente para intentar.
- **Ajuste por cola** (α): cuánto se mueve ese umbral a medida que se llena la cola humana.
- **Intentos** (r): cuántas veces puede intentar el agente antes de derivar.

Cuando llega el ticket *i* de severidad *s*, el agente lo intenta solo si su puntaje alcanza el umbral efectivo:

$$
\theta^{\mathrm{ef}} = \mathrm{clip}(\theta_s + \alpha_s \rho, 0.40, 0.99)
$$

donde ρ va de 0 (nadie espera) a 1 (12 o más tickets en espera).

### Qué optimizamos

Minimizamos dos objetivos a la vez. El primero es el costo promedio por ticket: intentos de IA (*n*), trabajo humano (*y*) y multas cuando el tiempo de resolución *W* supera el plazo τ. El segundo es el riesgo, el promedio de errores silenciosos (*e*) ponderado por el daño *w* de cada severidad:

$$
f_1 = \frac{1}{N} \sum_{i=1}^{N} \left( 0.5 n_i + 6 y_i + P_{s_i} \mathbf{1}[W_i > \tau_{s_i}] \right)
$$

$$
f_2 = \frac{1}{N} \sum_{i=1}^{N} w_{s_i} e_i
$$

Una regla es válida solo si al menos 95% de los tickets críticos se cierra dentro de su plazo.

## La búsqueda: NSGA-II

![Ciclo de cuatro pasos: generar, simular, seleccionar y combinar.](figuras/fig2_search_es.png)

***Figura 2.** Una generación de la búsqueda. Cada tarjeta representa una regla y sus barras, los tres ajustes. El diagrama muestra la configuración de referencia.*

El costo depende de las colas y de multas que se activan al vencer un plazo, así que no hay una fórmula simple que optimizar. Usamos NSGA-II [11], un algoritmo evolutivo estándar para problemas con objetivos en conflicto. Funciona como un torneo por rondas: genera reglas, las simula, conserva los mejores equilibrios y los combina para crear reglas nuevas.

Dentro de una corrida, todas las reglas enfrentan exactamente los mismos tickets simulados, de modo que las diferencias vienen de la regla y no de la suerte. El experimento principal tiene 135 corridas: nueve configuraciones del algoritmo, con 15 semillas aleatorias cada una y 3.000 evaluaciones por corrida.

Comparamos las reglas evolutivas con dos referencias:

- **Regla experta:** un umbral de 0,80 para toda severidad, que baja hasta 0,60 cuando la cola se llena.
- **Umbrales únicos:** 180 combinaciones de un umbral común y un número de intentos común.

## Resultados

### Menor costo con el mismo riesgo

![Las reglas evolutivas cuestan menos que los umbrales únicos con el mismo riesgo en casi todo el rango.](figuras/fig3_tradeoff_es.png)

***Figura 3.** Cada punto de una línea es una regla; más abajo y a la izquierda es mejor. Los círculos marcan la regla más barata de cada una de las 15 corridas de referencia con riesgo no mayor que el de la experta. Medido en los 10 escenarios de selección.*

El hipervolumen de un conjunto de reglas resume qué tan buenos son sus equilibrios. En las 135 corridas fue mayor que el de las 180 reglas de umbral único (0,789). Cada corrida encontró además al menos una regla con menor costo y menor riesgo que la regla experta.

Para comparar en igualdad de condiciones, tomamos de cada una de las 15 corridas de referencia la regla más barata cuyo riesgo no superaba el de la regla experta. Luego congelamos esas 15 reglas y las medimos en 30 escenarios nuevos:

| Promedio en 30 escenarios nuevos | Regla experta | Mejor umbral único | Reglas evolutivas (media de 15) |
|---|---|---|---|
| Costo por ticket | 3,40 | 3,44 | **2,75** |
| Riesgo ponderado | 0,097 | 0,094 | **0,089** |
| Tickets derivados | 48,9% | 49,6% | 36,1% |
| Tickets que encuentran cola | 27,9% | 33,5% | 17,1% |
| Errores silenciosos, toda severidad | 3,6% | 3,6% | 6,0% |
| Críticos dentro del plazo | 96,9% | 96,9% | 96,4% |

Las 15 reglas fueron más baratas y menos riesgosas que la regla experta. En los 10 escenarios usados para elegirlas, la reducción fue de 20,5%; en los nuevos fue de 19,2%, así que la selección era solo un poco optimista. Afinar un umbral único no mejoró a la regla experta.

### La regla que emerge

![Umbrales promedio: 0,94 crítico, 0,79 medio y 0,46 bajo, frente a 0,80 de la regla experta.](figuras/fig4_thresholds_es.png)

***Figura 4.** Puntaje de confianza mínimo por severidad en las 15 reglas elegidas, antes del ajuste por cola. Punto: promedio. Barra: del mínimo al máximo.*

El algoritmo partió sin saber que los tickets críticos merecen más cautela; solo sabía que sus errores pesan más. En las 15 reglas, el umbral de severidad baja fue siempre el menor y el crítico fue siempre el mayor. Los valores exactos varían entre corridas, así que importa más el orden que los decimales.

Estos números son puntos de corte sobre un puntaje sintético. Un umbral de 0,94 no significa 94% de aciertos, y no se debe copiar a producción.

### A dónde van los errores

![Errores silenciosos: crítico de 0,41 a 0,04, medio de 1,2 a 1,3, bajo de 2,0 a 4,7.](figuras/fig5_silent_errors_es.png)

***Figura 5.** Errores silenciosos por cada 100 tickets que ingresan, por severidad, en 30 escenarios nuevos. Se cuentan antes de aplicar los pesos de daño.*

Las reglas alejan los errores de los tickets donde hacen más daño. Los errores silenciosos en tickets críticos bajan de 0,41 a 0,04 por cada 100 tickets. En los de severidad baja suben de 2,0 a 4,7. Si ese intercambio es aceptable lo decide el negocio. El valor de la regla es que lo deja a la vista.

### Qué produjo la mejora

![Costo: experta 3,40, umbral por severidad 3,06, más reintentos 2,73, más ajuste por cola 2,75.](figuras/fig6_levers_es.png)

***Figura 6.** Costo simulado por ticket al sumar ajustes a las 15 reglas, en 30 escenarios nuevos. Las reglas no se volvieron a optimizar al quitar ajustes.*

Quitamos ajustes a las 15 reglas para ver qué aporta cada uno. Los umbrales por severidad, con un solo intento, bajaron el costo 10% y dieron el menor riesgo (0,075). Sumar reintentos llevó la reducción a 20% y consumió parte de ese margen de riesgo (0,090).

El ajuste por cola no aportó nada medible. Fue una sorpresa, porque en el modelo de Wang y Rachev [12] la mejor política tolera más riesgo de automatización cuando crece la cola humana. Nuestro resultado no contradice el suyo. Con demanda estable, las buenas reglas mantienen corta la cola, así que hay poco ante lo cual reaccionar. En el conjunto completo de reglas evolutivas, quitar el ajuste cambió el costo 0,03% en la mediana, aunque llegó a 8,4% en el percentil 90, entre las reglas que derivan mucho.

### ¿Se sostiene si nuestros supuestos están mal?

![Reducciones de costo de 10 a 22 por ciento en nueve escenarios.](figuras/fig7_robustness_es.png)

***Figura 7.** Cambio promedio del costo de las 15 reglas frente a la regla experta al cambiar un supuesto. La barra punteada indica un riesgo ponderado claramente mayor que el de la experta.*

Cambiamos un supuesto a la vez y medimos las mismas 15 reglas sin volver a optimizarlas. La reducción de costo se mantuvo entre 14% y 22% en siete de las ocho alternativas. Dos casos merecen atención:

- **Demanda 20% mayor.** La reducción cae a 10%, y 3 de las 15 reglas salen más caras que la regla experta. Una regla ajustada para un nivel de demanda necesita revisión cuando la demanda cambia.
- **Pesos de error más parejos (5, 2 y 1).** El costo es el mismo, pero el riesgo ponderado queda 16% por encima del de la regla experta. La conclusión depende de cuánto peor es un error crítico, y eso solo lo puede fijar el negocio.

### Qué ajustes del algoritmo importan

![Hipervolumen medio de 0,819 con 20 reglas, 0,841 con 60 y 0,846 con 120.](figuras/fig8_population_es.png)

***Figura 8.** Hipervolumen por tamaño de población. Cada punto es una corrida y la línea negra es el promedio de 15 corridas. El eje vertical no parte de cero.*

Variamos el tamaño de población, el cruce, la mutación y el índice de distribución, uno a la vez. Solo el tamaño de población tuvo un efecto estadísticamente significativo en el hipervolumen (Kruskal-Wallis, H = 33,8, p = 4,6 × 10⁻⁸; p ≥ 0,11 en los demás). Con el mismo presupuesto, 120 reglas candidatas por generación funcionaron mejor que 60 o 20.

### ¿Valió la pena evolucionar?

![NSGA-II se mantiene sobre la búsqueda aleatoria en todos los presupuestos y termina sobre la grilla.](figuras/fig9_search_methods_es.png)

***Figura 9.** Hipervolumen promedio de 15 semillas a medida que cada método simula más reglas. La grilla solo tiene sentido con su presupuesto completo. El eje vertical no parte de cero.*

Es justo preguntar si bastaba una búsqueda más simple. Dimos a tres métodos el mismo presupuesto de 3.000 reglas, los mismos escenarios y las mismas 15 semillas, y dejamos que cada uno conservara todas las buenas reglas que encontró:

| Método de búsqueda | Hipervolumen | Costo en escenarios nuevos | Reducción frente a la regla experta |
|---|---|---|---|
| Búsqueda aleatoria en los nueve ajustes | 0,842 | 2,68 | 21,3% |
| Grilla: 10 umbrales por severidad, número de intentos común | 0,844 | 2,69 | 20,9% |
| NSGA-II, configuración de referencia | **0,848** | **2,65** | **22,1%** |

Salen dos conclusiones, y la primera invita a la humildad:

1. **La mayor parte de la mejora viene de tratar distinto a cada severidad.** Cualquiera de las tres búsquedas la encuentra cuando la regla lo permite. Un umbral único, aun afinado, no la logra.
2. **Evolucionar suma una ventaja moderada pero consistente.** Su curva fue mejor que la de la búsqueda aleatoria en 14 de 15 semillas (Wilcoxon, p = 0,008) y mejor que la de la grilla en 13 de 15 (p = 0,055). Con 1.200 reglas igualó lo que la búsqueda aleatoria logró con 3.000, es decir, 60% menos simulaciones. Para la regla puntual a riesgo controlado, la ventaja en costo frente a la búsqueda aleatoria fue de cerca de 1% y no fue estadísticamente significativa (p = 0,064).

Aquí la reducción es de 22% y no de 19% porque cada método conserva todas las buenas reglas que evaluó. En el experimento principal, NSGA-II conserva solo su población final de 60. Mantenemos 19% como cifra principal porque es el resultado del diseño original.

Con tres severidades, una grilla todavía es viable. Se multiplica por diez con cada categoría nueva que tenga su propio umbral: seis categorías exigirían tres millones de reglas. Ahí esperaríamos que evolucionar importe más, aunque no lo probamos.

## Qué llevaríamos a un comité de IA

Estas recomendaciones son nuestra lectura de los resultados. La simulación no las demuestra.

1. **Darle un dueño al umbral.** Moverlo cambia el costo y el riesgo, así que necesita un responsable, un registro de cambios y una fecha de revisión. Es consistente con el marco de gestión de riesgos de IA del NIST, que pide roles claros, revisión periódica y monitoreo después del despliegue [13].
2. **Medir el costo por caso bien resuelto.** La FinOps Foundation recomienda seguir el costo por resultado exitoso en lugar de mirar solo los tokens [14]. Nuestra simulación mide el costo por ticket que ingresa, que es un primer paso.
3. **Auditar lo que el agente cierra.** Un tablero basado en cierres y reclamos puede ocultar los errores silenciosos. Una muestra aleatoria por severidad, revisada por una persona, permite estimarlos.
4. **Pedir la curva, no un número.** Una curva de equilibrio permite que quienes responden por el riesgo elijan un punto.

### Cómo probarlo con tus propios datos

1. **Reúne cinco insumos** de tickets cerrados: llegadas por severidad, tiempos de resolución, costo por intento y por caso humano, multas por plazo, y la confianza del agente junto con su resultado real.
2. **Audita una muestra de casos cerrados** para estimar cuántos errores nadie reporta. Es el insumo menos conocido y uno de los más importantes.
3. **Empieza simple.** Primero separa los umbrales por severidad. Si con eso basta, detente ahí.
4. **Busca con simulación** cuando haya más categorías, colas compartidas o varias metas.
5. **Prueba en modo sombra**, donde la regla recomienda sin actuar, antes de darle tickets reales.

## Limitaciones

- **Datos sintéticos.** Los costos, las tasas de detección y los puntajes de confianza son supuestos. No encontramos datos públicos comparables para validar el 60% de detección.
- **Diferencias de severidad incorporadas.** El simulador supone que los errores en tickets críticos pesan más. Los resultados muestran qué reglas funcionan bajo ese supuesto, no el tamaño de la mejora en una empresa real.
- **El costo simulado no es caja.** Los seis especialistas siguen ahí. Derivar menos libera capacidad, pero no reduce por sí solo la planilla.
- **Humanos perfectos.** En el modelo los especialistas nunca se equivocan, lo que favorece derivar.
- **Demanda y calibración estables.** No probamos picos repentinos ni cambios en la confiabilidad del agente.
- **Pocos optimizadores comparados.** Comparamos NSGA-II con búsqueda aleatoria y con una grilla, no con optimización bayesiana ni aprendizaje por refuerzo. No garantiza reglas óptimas.

El siguiente paso es repetir el ejercicio con datos reales de tickets y picos de demanda.

## Código y reproducibilidad

El simulador, el experimento y los resultados están en la carpeta [`codigo/`](codigo/). Repetir las 15 corridas de referencia reprodujo exactamente los hipervolúmenes publicados.

**Contribuciones.** Gabriel Villayzán concibió la idea y lideró el diseño, la implementación, el análisis y la redacción. Adolfo Molina y Bastian Campos contribuyeron al proyecto de curso del que se adapta este artículo.

**Uso de IA.** Se usaron herramientas de IA como apoyo en el código, las figuras, la redacción y la edición. Los autores son responsables del contenido.

## Referencias

1. Alves, J. V., Leitão, D., Jesus, S., et al. (2024). [Cost-sensitive learning to defer to multiple experts with workload constraints](https://arxiv.org/abs/2403.06906). *Transactions on Machine Learning Research*.
2. Lykouris, T., and Weng, W. (2025). [Learning to defer in congested systems: The AI-human interplay](https://arxiv.org/abs/2402.12237v4). arXiv:2402.12237v4.
3. Saketos, V., Réveillard, W., Proutière, A., Dalleiger, S., and Xiao, M. (2026). [To defer or not to defer? Online learning with LLMs and congested experts](https://arxiv.org/abs/2610.15128). arXiv:2610.15128.
4. Pangan, K. (2025). [A practical guide to setting confidence thresholds for AI responses](https://eesel.ai/blog/setting-confidence-thresholds-for-ai-responses). eesel AI, vendor guide.
5. Rezvanjoo, H. (2026). [The threshold is a price, not a percentage](https://towardsdatascience.com/the-threshold-is-a-price-not-a-percentage/). *Towards Data Science*.
6. Tan, B., Ma, H., and Mei, Y. (2017). [A NSGA-II-based approach for service resource allocation in cloud](https://homepages.ecs.vuw.ac.nz/foswiki/pub/Users/HMa/ProjectResourses/tan-cec2017.pdf). IEEE.
7. Cho, C.-H. (2026). [FinOps-aware budget-constrained optimization for cloud resource management](https://doi.org/10.3390/app16073302). *Applied Sciences*, 16(7), 3302.
8. Yu, S., Goudarzi, M., and Toosi, A. N. (2025). [Efficient routing of inference requests across LLM instances in cloud-edge computing](https://arxiv.org/abs/2507.15553). arXiv:2507.15553.
9. Kirchdorfer, L., Doumeni, A., van der Aa, H., and López, H. A. (2026). [From global policies to local strategies: Multi-objective optimization of resource-specific handover policies](https://arxiv.org/abs/2606.01857). arXiv:2606.01857.
10. Montanari, G., Scarsini, M., and Perchet, V. (2026). [Learning when to automate: Queue control in human-AI service systems](https://arxiv.org/abs/2607.06017). arXiv:2607.06017.
11. Deb, K., Pratap, A., Agarwal, S., and Meyarivan, T. (2002). [A fast and elitist multiobjective genetic algorithm: NSGA-II](https://doi.org/10.1109/4235.996017). *IEEE Transactions on Evolutionary Computation*, 6(2), 182-197.
12. Wang, Z., and Rachev, S. T. (2026). [Operating imperfect AI: Reliability drift and human congestion](https://arxiv.org/abs/2601.22295). arXiv:2601.22295.
13. National Institute of Standards and Technology (2023). [AI Risk Management Framework, core functions](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) (Govern 1.5, 2.1 and 3.2; Manage 4.1).
14. FinOps Foundation (2026). [FinOps for AI overview](https://www.finops.org/wg/finops-for-ai-overview/).


## Licencia

Código y artículo bajo licencia [MIT](LICENSE).

## Cómo citar

```bibtex
@misc{villayzan2026escalamiento,
  title  = {¿Cuándo debe un agente de IA pasarle el caso a una persona? Reglas de derivación evolutivas para una mesa de ayuda congestionada},
  author = {Villayzán, Gabriel and Molina, Adolfo and Campos, Bastian},
  year   = {2026},
  note   = {Magíster en Inteligencia Artificial, Universidad Adolfo Ibáñez},
  url    = {https://github.com/Gabovillayzan/escalamientoHumanoIAEvolutivo}
}
```

---

<a id="english"></a>

[Español](#espanol) | **English**

# When Should an AI Agent Hand the Case to a Person? Evolving Escalation Rules for a Congested Help Desk

**Gabriel Villayzán, Adolfo Molina and Bastian Campos**\
MSc in Artificial Intelligence, Universidad Adolfo Ibáñez, Chile · Contact: gvillayzan@alumnos.uai.cl

## Executive summary

An AI agent on the front line of a help desk has to decide, ticket by ticket, whether to try to solve the problem or pass it to a specialist. A simple way to decide is a single confidence threshold for every ticket. We simulated a help desk with limited human capacity and searched for better rules with an evolutionary algorithm.

- **Result.** Rules that differ by severity cut the simulated cost per ticket by 19% (from 3.40 to 2.75) against an expert rule, without raising severity-weighted risk. We measured this on 30 scenarios that were not used to find or choose the rules.
- **How.** The rules ask for more confidence where a mistake does more harm: about 0.94 for critical tickets, 0.79 for medium and 0.46 for low severity.
- **Why evolution.** Cost and risk pull in opposite directions, and queues can only be evaluated by simulation. An evolutionary search handles both and returns a menu of options instead of one number. With the same budget it beat random search and a manual grid, by a modest margin.
- **Trade-off.** Silent errors on critical tickets fall about tenfold, but the total number rises from 3.6 to 6.0 per 100 tickets, because the rules accept more errors on low-severity tickets.
- **Limits.** All data is synthetic. The gain halves when demand grows by 20%. This is evidence about the shape of a good rule, not a savings forecast.

Code, results and a Spanish version of this article are available on [GitHub](https://github.com/Gabovillayzan/escalamientoHumanoIAEvolutivo) under the MIT license.

## The problem: two ways to get it wrong

If the agent escalates too little, some of its mistakes go undetected. The ticket is closed, the user has a bad answer and nobody knows. We call these *silent errors*.

If the agent escalates too much, specialists become the bottleneck. In our scenario, sending every ticket to people would load them to about 1.38 times their capacity. The queue grows and service levels are missed.

Escalating according to risk and human capacity is not a new idea. The literature on *learning to defer* studies when a model should hand a decision to an expert, including experts with limited workload [1] and queues of human reviewers [2, 3]. Our contribution is applied: we use an established optimization method to search for rules that an operations manager can read, in a simulator that combines severity, service levels, retries and undetected errors.

## Why an evolutionary algorithm

### How thresholds are often set

Practical guides suggest confidence ranges by type of topic [4], or a formula: escalate when the expected cost of an error exceeds the cost of asking a person [5]. The formula is a good starting point and we recommend it for simple cases. It decides one ticket at a time, however, and the queue connects all the tickets: each case sent to a person delays the next one.

| | Threshold set by hand or by formula | Evolved rules (this work) |
|---|---|---|
| How it is set | Judgment, guide or cost ratio | 3,000 simulated rules per run |
| What it considers | Confidence and, at best, the cost of an error | Severity, queue, retries and service levels together |
| What it delivers | One value | A curve of cost and risk options |
| What it needs | Little data, minutes of work | A simulator with credible assumptions |

### Why this problem suits evolution

- **Two goals in conflict.** There is no single best rule. A population of rules can cover the whole cost and risk curve in one run.
- **No usable formula or gradient.** Penalties switch on at a deadline and queues react to every decision. The algorithm only needs to simulate a rule and compare the result.
- **Settings that interact.** All severities compete for the same six specialists, so tuning each threshold separately can mislead.
- **Readable output.** The result is nine numbers that a committee can review, not a black-box model.

It is also cheap to run: about 70 seconds per run on one CPU core, with no GPU and no calls to a language model.

### What has been published

Evolutionary algorithms are well established for infrastructure cost, for example to assign cloud services to machines [6]. Under the FinOps label they are much less common. On December 22, 2026 we searched titles and abstracts in OpenAlex, an open index of research. About 600 works mention FinOps. Only nine of them also matched *evolutionary*, *genetic*, *NSGA-II* or *bio-inspired*. After reading titles and abstracts, five were relevant, and all five deal with cloud infrastructure. One of them uses NSGA-II only as a baseline and reports a much faster specialized method [7].

The closest studies come from other fields. NSGA-II has tuned thresholds to route requests between language models [8] and has optimized handovers between the people and resources of a business process [9]. Montanari et al. control an AI and human queue with online learning, without evolution [10].

We did not find a study that uses an evolutionary algorithm to decide when an AI agent should hand a case to a person while counting undetected errors. This was a quick search in one index plus web searches, not a systematic review, so we present it as a gap worth exploring and not as proof of being first.

## The simulated help desk

![Critical, medium and low tickets reach an escalation rule that sends them to the AI agent or to six specialists.](figuras/fig1_routing_en.png)

***Figure 1.** Path of a ticket. The escalation rule compares the agent's confidence score with a threshold. Tickets below it, and those the agent fails to solve, join the specialists' queue.*

We built a discrete-event simulator, a program that plays out every arrival, attempt and queue in time order. Its main assumptions are:

| Component | Assumption |
|---|---|
| Demand | 2,000 tickets per scenario, 20 per hour, random (Poisson) arrivals |
| Severity mix | 15% critical, 35% medium, 50% low |
| AI agent | 6 minutes per attempt; confidence score overstates real accuracy by 0.10, 0.05 and 0.03 (critical, medium, low) |
| Error detection | Users detect 60% of the agent's errors; the rest are silent |
| Specialists | 6 people, one queue ordered by severity |
| Service levels | 2, 8 and 24 hours, with penalties of 40, 12 and 4 cost units |
| Unit costs | 0.5 per AI attempt, 6 per ticket handled by a person |
| Harm of a silent error | Weights of 10, 3 and 1 |

These values are assumptions, not measurements from a real operation. The 12 to 1 cost ratio compares one human resolution with one AI attempt, not with one resolved case.

### What a rule looks like

Each rule has three settings per severity level, nine numbers in total:

- **Threshold** (θ): the minimum confidence score the agent needs to try.
- **Queue adjustment** (α): how much that threshold moves as the human queue fills up.
- **Attempts** (r): how many times the agent can try before it must escalate.

When ticket *i* of severity *s* arrives, the agent tries only if its score reaches the effective threshold:

$$
\theta^{\mathrm{eff}} = \mathrm{clip}(\theta_s + \alpha_s \rho, 0.40, 0.99)
$$

where ρ goes from 0 (nobody waiting) to 1 (12 or more tickets waiting).

### What we optimize

We minimize two objectives at the same time. The first is the average cost per ticket: AI attempts (*n*), human work (*y*) and penalties when the resolution time *W* exceeds the service level τ. The second is risk, the average of silent errors (*e*) weighted by the harm *w* of each severity:

$$
f_1 = \frac{1}{N} \sum_{i=1}^{N} \left( 0.5 n_i + 6 y_i + P_{s_i} \mathbf{1}[W_i > \tau_{s_i}] \right)
$$

$$
f_2 = \frac{1}{N} \sum_{i=1}^{N} w_{s_i} e_i
$$

A rule is valid only if at least 95% of critical tickets are closed within their service level.

## The search: NSGA-II

![Cycle of four steps: generate, simulate, select and combine.](figuras/fig2_search_en.png)

***Figure 2.** One generation of the search. Each card stands for a rule and its bars for the three settings. The diagram shows the reference configuration.*

Cost depends on queues and on penalties that switch on at a deadline, so there is no simple formula to optimize. We used NSGA-II [11], a standard evolutionary algorithm for problems with competing objectives. It works like a tournament in rounds: it generates rules, simulates them, keeps the best trade-offs and combines them to create new ones.

Every rule in a run faces exactly the same simulated tickets, so differences come from the rule and not from luck. The main experiment has 135 runs: nine configurations of the algorithm with 15 random seeds each and 3,000 evaluations per run.

We compared the evolved rules with two references:

- **Expert rule:** a threshold of 0.80 for every severity, which drops to 0.60 as the queue fills up.
- **Single thresholds:** 180 combinations of one common threshold and one common number of attempts.

## Results

### Lower cost at the same risk

![Evolved rules cost less than single thresholds at the same risk across most of the range.](figuras/fig3_tradeoff_en.png)

***Figure 3.** Every point on a line is a rule; down and to the left is better. Circles mark the cheapest rule of each of the 15 reference runs with no more risk than the expert rule. Measured on the 10 selection scenarios.*

The hypervolume of a set of rules summarizes how good its trade-offs are. In all 135 runs it was higher than that of the 180 single-threshold rules (0.789). Each run also found at least one rule with lower cost and lower risk than the expert rule.

For a fair comparison, we took from each of the 15 reference runs the cheapest rule whose risk did not exceed that of the expert rule. We then froze those 15 rules and measured them on 30 new scenarios:

| Average on 30 new scenarios | Expert rule | Best single threshold | Evolved rules (mean of 15) |
|---|---|---|---|
| Cost per ticket | 3.40 | 3.44 | **2.75** |
| Weighted risk | 0.097 | 0.094 | **0.089** |
| Tickets escalated | 48.9% | 49.6% | 36.1% |
| Tickets that find a queue | 27.9% | 33.5% | 17.1% |
| Silent errors, all severities | 3.6% | 3.6% | 6.0% |
| Critical tickets on time | 96.9% | 96.9% | 96.4% |

All 15 rules were cheaper and less risky than the expert rule. On the 10 scenarios used to select them, the reduction was 20.5%; on new scenarios it was 19.2%, so the selection was only slightly optimistic. Tuning a single threshold did not improve on the expert rule.

### The rule that emerges

![Thresholds average 0.94 for critical, 0.79 for medium and 0.46 for low severity, against 0.80 in the expert rule.](figuras/fig4_thresholds_en.png)

***Figure 4.** Minimum confidence score by severity in the 15 selected rules, before any queue adjustment. Dot: mean. Bar: minimum to maximum.*

The algorithm started without knowing that critical tickets deserve more caution, only that their errors weigh more. In the 15 rules, the threshold for low severity was always the lowest, and the critical one was always the highest. The exact values vary between runs, so the order matters more than the decimals.

These numbers are cut-off points on a synthetic score. A threshold of 0.94 does not mean 94% accuracy, and it should not be copied into production.

### Where the errors go

![Silent errors: critical 0.41 to 0.04, medium 1.2 to 1.3, low 2.0 to 4.7.](figuras/fig5_silent_errors_en.png)

***Figure 5.** Silent errors per 100 incoming tickets, by severity, on 30 new scenarios. They are counted before applying the harm weights.*

The rules move errors away from the tickets where they do the most harm. Silent errors on critical tickets drop from 0.41 to 0.04 per 100 tickets. On low-severity tickets they rise from 2.0 to 4.7. Whether that exchange is acceptable is a business decision. The value of the rule is that it makes the exchange explicit.

### What produced the improvement

![Cost: expert 3.40, thresholds by severity 3.06, plus retries 2.73, plus queue adjustment 2.75.](figuras/fig6_levers_en.png)

***Figure 6.** Simulated cost per ticket as settings are added to the 15 rules, on 30 new scenarios. The rules were not optimized again after removing settings.*

We removed settings from the 15 rules to see what each one adds. Severity-specific thresholds with a single attempt cut the cost by 10% and gave the lowest risk (0.075). Adding retries took the reduction to 20% and used up part of that risk margin (0.090).

The queue adjustment added nothing measurable. This was a surprise, because in the model of Wang and Rachev [12] the best policy tolerates more automation risk when the human queue grows. Our result does not contradict theirs. With steady demand, good rules keep the queue short, so there is little to react to. Across the whole set of evolved rules, removing the adjustment changed the cost by a median of 0.03%, although the change reached 8.4% at the 90th percentile, among rules that escalate a lot.

### Does it hold if our assumptions are wrong?

![Cost reductions from 10 to 22 percent across nine scenarios.](figuras/fig7_robustness_en.png)

***Figure 7.** Average change in cost of the 15 rules against the expert rule when one assumption changes. A dashed bar means clearly higher weighted risk than the expert rule.*

We changed one assumption at a time and measured the same 15 rules without optimizing them again. The cost reduction stayed between 14% and 22% in seven of the eight alternatives. Two cases deserve attention:

- **Demand 20% higher.** The reduction falls to 10%, and 3 of the 15 rules become more expensive than the expert rule. A rule tuned for one level of demand needs review when demand changes.
- **Flatter error weights (5, 2 and 1).** The cost is the same, but weighted risk is 16% higher than with the expert rule. The conclusion depends on how much worse a critical error is, and only the business can set that.

### Which algorithm settings matter

![Mean hypervolume 0.819 with 20 rules, 0.841 with 60 and 0.846 with 120.](figuras/fig8_population_en.png)

***Figure 8.** Hypervolume by population size. Each dot is one run and the black line is the mean of 15 runs. The vertical axis does not start at zero.*

We varied population size, crossover, mutation and the distribution index, one at a time. Only population size had a statistically significant effect on hypervolume (Kruskal-Wallis, H = 33.8, p = 4.6 × 10⁻⁸; p ≥ 0.11 for the others). With the same budget, 120 candidate rules per generation worked better than 60 or 20.

### Was evolution worth it?

![NSGA-II stays above random search at every budget and ends above the grid.](figuras/fig9_search_methods_en.png)

***Figure 9.** Average hypervolume over 15 seeds as each method simulates more rules. The grid only makes sense with its full budget. The vertical axis does not start at zero.*

A fair question is whether a simpler search would do. We gave three methods the same budget of 3,000 rules, the same scenarios and the same 15 seeds, and let each keep every good rule it found:

| Search method | Hypervolume | Cost on new scenarios | Reduction against the expert rule |
|---|---|---|---|
| Random search over the nine settings | 0.842 | 2.68 | 21.3% |
| Grid: 10 thresholds per severity, common number of attempts | 0.844 | 2.69 | 20.9% |
| NSGA-II, reference configuration | **0.848** | **2.65** | **22.1%** |

Two conclusions follow, and the first one is humbling:

1. **Most of the saving comes from treating severities differently.** Any of the three searches finds it once the rule allows it. A single threshold, even when tuned, does not.
2. **Evolution adds a modest but consistent advantage.** Its curve was better than that of random search in 14 of 15 seeds (Wilcoxon, p = 0.008) and better than the grid in 13 of 15 (p = 0.055). With 1,200 rules it matched what random search achieved with 3,000, which is 60% fewer simulations. For the single rule at controlled risk, the cost advantage over random search was about 1% and not statistically significant (p = 0.064).

The reduction here is 22% and not 19% because each method keeps every good rule it evaluated. In the main experiment, NSGA-II keeps only its final population of 60. We keep 19% as the headline because it is the result of the original design.

With three severities, a grid is still feasible. It multiplies by ten with each new category that has its own threshold: six categories would need three million rules. That is where we would expect evolution to matter more, although we did not test it.

## What we would take to an AI committee

These recommendations are our reading of the results. The simulation does not prove them.

1. **Give the threshold an owner.** Moving it changes both cost and risk, so it needs a responsible person, a change log and a review date. This is consistent with the NIST AI Risk Management Framework, which asks for clear roles, periodic review and monitoring after deployment [13].
2. **Measure the cost per correctly resolved case.** The FinOps Foundation recommends tracking cost per successful outcome instead of looking only at tokens [14]. Our simulation measures cost per incoming ticket, which is a first step.
3. **Audit what the agent closes.** A dashboard based on closed tickets and complaints can hide silent errors. A random sample by severity, reviewed by a person, can estimate them.
4. **Ask for the curve, not for a number.** A trade-off curve lets the people accountable for risk choose a point on it.

### How to try it with your own data

1. **Collect five inputs** from closed tickets: arrivals by severity, resolution times, cost per attempt and per human case, service level penalties, and the agent's confidence with its real outcome.
2. **Audit a sample of closed cases** to estimate how many errors nobody reports. This is the least known input and one of the most important.
3. **Start simple.** Separate thresholds by severity first. If that is enough, stop there.
4. **Search with simulation** when there are more categories, shared queues or several goals.
5. **Test in shadow mode**, where the rule makes recommendations without acting, before giving it real tickets.

## Limitations

- **Synthetic data.** Costs, detection rates and confidence scores are assumptions. We found no comparable public data to validate the 60% detection rate.
- **Built-in severity differences.** The simulator assumes that errors on critical tickets weigh more. The results show which rules work under that assumption, not how large the gain would be in a real company.
- **Simulated cost is not cash.** The six specialists stay in place. Escalating less frees capacity but does not reduce payroll by itself.
- **Perfect humans.** Specialists never make mistakes in the model, which favors escalation.
- **Steady demand and calibration.** We did not test sudden bursts or a drift in the agent's reliability.
- **Few optimizers compared.** We tested NSGA-II against random search and a grid, not against Bayesian optimization or reinforcement learning. It does not guarantee optimal rules.

The next step is to repeat the exercise with real ticket data and bursts of demand.

## Code and reproducibility

The simulator, the experiment and the result files are in the [`codigo/`](codigo/) folder. Repeating the 15 reference runs reproduced the published hypervolumes exactly.

**Contributions.** Gabriel Villayzán conceived the idea and led the design, implementation, analysis and writing. Adolfo Molina and Bastian Campos contributed to the course project from which this article is adapted.

**Use of AI.** AI tools assisted with the code, figures, drafting and editing. The authors are responsible for the content.

## References

1. Alves, J. V., Leitão, D., Jesus, S., et al. (2024). [Cost-sensitive learning to defer to multiple experts with workload constraints](https://arxiv.org/abs/2403.06906). *Transactions on Machine Learning Research*.
2. Lykouris, T., and Weng, W. (2025). [Learning to defer in congested systems: The AI-human interplay](https://arxiv.org/abs/2402.12237v4). arXiv:2402.12237v4.
3. Saketos, V., Réveillard, W., Proutière, A., Dalleiger, S., and Xiao, M. (2026). [To defer or not to defer? Online learning with LLMs and congested experts](https://arxiv.org/abs/2610.15128). arXiv:2610.15128.
4. Pangan, K. (2025). [A practical guide to setting confidence thresholds for AI responses](https://eesel.ai/blog/setting-confidence-thresholds-for-ai-responses). eesel AI, vendor guide.
5. Rezvanjoo, H. (2026). [The threshold is a price, not a percentage](https://towardsdatascience.com/the-threshold-is-a-price-not-a-percentage/). *Towards Data Science*.
6. Tan, B., Ma, H., and Mei, Y. (2017). [A NSGA-II-based approach for service resource allocation in cloud](https://homepages.ecs.vuw.ac.nz/foswiki/pub/Users/HMa/ProjectResourses/tan-cec2017.pdf). IEEE.
7. Cho, C.-H. (2026). [FinOps-aware budget-constrained optimization for cloud resource management](https://doi.org/10.3390/app16073302). *Applied Sciences*, 16(7), 3302.
8. Yu, S., Goudarzi, M., and Toosi, A. N. (2025). [Efficient routing of inference requests across LLM instances in cloud-edge computing](https://arxiv.org/abs/2507.15553). arXiv:2507.15553.
9. Kirchdorfer, L., Doumeni, A., van der Aa, H., and López, H. A. (2026). [From global policies to local strategies: Multi-objective optimization of resource-specific handover policies](https://arxiv.org/abs/2606.01857). arXiv:2606.01857.
10. Montanari, G., Scarsini, M., and Perchet, V. (2026). [Learning when to automate: Queue control in human-AI service systems](https://arxiv.org/abs/2607.06017). arXiv:2607.06017.
11. Deb, K., Pratap, A., Agarwal, S., and Meyarivan, T. (2002). [A fast and elitist multiobjective genetic algorithm: NSGA-II](https://doi.org/10.1109/4235.996017). *IEEE Transactions on Evolutionary Computation*, 6(2), 182-197.
12. Wang, Z., and Rachev, S. T. (2026). [Operating imperfect AI: Reliability drift and human congestion](https://arxiv.org/abs/2601.22295). arXiv:2601.22295.
13. National Institute of Standards and Technology (2023). [AI Risk Management Framework, core functions](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) (Govern 1.5, 2.1 and 3.2; Manage 4.1).
14. FinOps Foundation (2026). [FinOps for AI overview](https://www.finops.org/wg/finops-for-ai-overview/).

