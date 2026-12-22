<a id="espanol"></a>

**Español** | [English](#english) | [Código y reproducción / Code](codigo/README.md)

# ¿Cuándo debe un agente de IA pasarle el caso a una persona? Reglas de derivación evolutivas para una mesa de ayuda congestionada

**Gabriel Villayzán, Adolfo Molina y Bastian Campos**\
Magíster en Inteligencia Artificial, Universidad Adolfo Ibáñez, Chile · Contacto: gvillayzan@alumnos.uai.cl

## Resumen ejecutivo

Un agente de IA atiende la primera línea de una mesa de ayuda (helpdesk). En cada ticket tiene que decidir si intenta resolverlo o si lo deriva (escala) a un especialista humano. Lo más simple es usar un solo umbral de confianza para todos los tickets. En este trabajo simulamos una mesa de ayuda con capacidad humana limitada y usamos un algoritmo evolutivo para buscar una mejor regla.

- **Qué logramos.** Las reglas encontradas bajan 19% el costo simulado por ticket (de 3,40 a 2,75) frente a una regla experta, sin subir el riesgo ponderado por severidad. Lo medimos en 30 escenarios nuevos, que no se usaron para buscar ni para elegir las reglas.
- **Cómo lo logran.** Piden más confianza donde un error hace más daño: cerca de 0,94 en tickets críticos, 0,79 en los medios y 0,46 en los de severidad baja.
- **Qué se paga a cambio.** Los errores silenciosos en tickets críticos bajan unas diez veces, pero el total sube de 3,6 a 6,0 por cada 100 tickets, porque se aceptan más errores en los tickets de severidad baja.
- **Qué aporta el algoritmo evolutivo.** Con el mismo presupuesto superó a una búsqueda aleatoria y a una grilla manual, aunque por un margen moderado. La mayor parte de la mejora viene de tratar distinto a cada severidad.
- **Qué límites tiene.** Todos los datos son sintéticos, y si la demanda crece 20% la mejora cae a la mitad. Sirve para entender qué forma tiene una buena regla. No es un pronóstico de ahorro.

## Por qué miré este problema

*Por Gabriel Villayzán*

Por mi perfil estoy enfocado en temas de gobierno, gestión de plataformas, y gestión y optimización de la capacidad. Es aquí donde, viendo temas de FinOps y como parte del curso de Sistemas Bioinspirados, nos pidieron un trabajo y yo decidí investigar en esta área para aplicarlo directamente a mi trabajo. Sé que tiene limitantes, pero al no encontrar mucha literatura científica al respecto encontré un buen nicho que vale la pena explorar.

## El problema: dos formas de equivocarse

*Por Gabriel Villayzán*

Cuando se deriva (escala) muy pocas veces a un humano, puede darse que algunos problemas no se lleguen a identificar, los llamados "errores silenciosos". Mientras que si se escala mucho a los especialistas humanos, podemos saturarlos y crear un cuello de botella, y llegar a incumplimientos, alargar plazos, etc. Lo que se busca es un equilibrio.

### Un ejemplo ilustrativo

Imaginemos que llegan dos tickets casi al mismo tiempo: una contraseña olvidada y la caída de un sistema crítico. En los dos, la IA tiene una confianza de 0,85.

- **Con un umbral único de 0,80,** la IA intenta resolver ambos. Si se equivoca con la contraseña, el usuario se molesta y vuelve a escribir. Si se equivoca con el sistema crítico y nadie lo reporta, el ticket queda cerrado y el problema sigue ahí. Ese es un error silencioso.
- **Con un umbral único de 0,95,** los dos tickets van a los especialistas. Ahora una contraseña ocupa el tiempo de una persona que hacía falta en otro lado, y la cola empieza a crecer.
- **Con un umbral por severidad,** el sistema crítico va a una persona y la contraseña la intenta la IA. Esta es la idea que exploramos.

En nuestro escenario, enviar todos los tickets a personas exigiría cerca de 1,38 veces su capacidad, así que derivar todo no es una opción.

Derivar según el riesgo y la capacidad humana no es algo nuevo. Existe una línea de investigación llamada *learning to defer* (aprender a ceder la decisión) que estudia cuándo un modelo debe pasarle una decisión a un experto, incluso con expertos de carga limitada [1] y con colas de revisores humanos [2, 3]. Nuestro aporte es aplicado: tomamos un método de optimización conocido y lo usamos para buscar reglas que un gerente de operaciones pueda leer, considerando a la vez la severidad, los plazos, los reintentos y los errores que nadie detecta.

## Por qué un algoritmo evolutivo

### Cómo se suelen fijar los umbrales

Algunas guías prácticas sugieren rangos de confianza según el tipo de tema [4]. Otra opción es una fórmula: derivar cuando el costo esperado de un error es mayor que el costo de preguntarle a una persona [5]. La fórmula es un buen punto de partida y la recomendamos para casos simples. Su limitante es que mira un ticket a la vez, mientras que en una cola todos los tickets están conectados: cada caso que se envía a una persona retrasa al siguiente.

| | Umbral fijado a mano o con fórmula | Reglas evolutivas (este trabajo) |
|---|---|---|
| Cómo se fija | Juicio, guía o relación de costos | 3.000 reglas simuladas por corrida |
| Qué considera | La confianza y, en el mejor caso, el costo de un error | Severidad, cola, reintentos y plazos en conjunto |
| Qué entrega | Un valor | Una curva de opciones de costo y riesgo |
| Qué necesita | Pocos datos, minutos de trabajo | Un simulador con supuestos creíbles |

### Por qué este problema se presta para esto

- **Hay dos metas que chocan.** Bajar el costo puede subir el riesgo, así que no existe una única regla óptima. El algoritmo trabaja con una población de reglas y puede cubrir toda la curva de costo y riesgo en una sola corrida.
- **No hay una fórmula ni un gradiente que ayude.** Las multas se activan al vencer un plazo y la cola reacciona a cada decisión. El algoritmo solo necesita simular una regla y comparar el resultado.
- **Los ajustes dependen unos de otros.** Todas las severidades comparten los mismos seis especialistas, así que afinar cada umbral por separado puede engañar.
- **El resultado se puede leer.** Son nueve números que un comité puede revisar, no un modelo de caja negra.

Además es barato de ejecutar: unos 70 segundos por corrida en un núcleo de CPU, sin GPU y sin llamadas a un modelo de lenguaje.

## Qué me sorprendió

*Por Gabriel Villayzán*

Me sorprendió que no haya mucha literatura científica al respecto y eso me motivó. Luego vinieron los comentarios positivos del profesor sobre el trabajo, porque la exploración de este algoritmo evolutivo para aplicarlo a FinOps, explícitamente el tema de escalamiento de IA a un humano, no está muy explorada. Lo validé con varias herramientas (Perplexity, Gemini, Claude), encontrando que sí es un buen tema que vale la pena explorar.

### Qué muestra una búsqueda rápida

Los algoritmos evolutivos están bien establecidos para problemas de optimización de costos de infraestructura, por ejemplo para asignar servicios en la nube a máquinas virtuales [6]. Bajo el nombre de FinOps aparecen mucho menos. El 22 de diciembre de 2026 buscamos en títulos y resúmenes de OpenAlex, un índice abierto de investigación:

- Unos 600 trabajos mencionan FinOps.
- Solo nueve de ellos coincidían además con *evolutionary*, *genetic*, *NSGA-II* o *bio-inspired*.
- Tras leer títulos y resúmenes, cinco eran pertinentes, y los cinco tratan de infraestructura en la nube. Uno de ellos usa NSGA-II solo como referencia y reporta un método especializado mucho más rápido [7].

Los estudios más cercanos vienen de otros campos. NSGA-II se ha usado para ajustar umbrales que reparten consultas entre modelos de lenguaje [8] y para optimizar los traspasos entre los recursos de un proceso de negocio [9]. Montanari y coautores controlan una cola compartida entre IA y humanos con aprendizaje en línea, sin evolución [10].

No encontramos un estudio que use un algoritmo evolutivo para decidir cuándo un agente de IA debe pasarle el caso a una persona y que además cuente los errores no detectados. Fue una búsqueda rápida en un índice, más búsquedas web, y no una revisión sistemática. Por eso lo presentamos como un espacio que vale la pena explorar.

## La mesa de ayuda simulada

![Los tickets llegan a una regla que los envía al agente de IA o a seis especialistas.](figuras/fig1_routing_es.png)

***Figura 1.** Recorrido de un ticket. La regla de derivación compara el puntaje de confianza del agente con un umbral. Los tickets que no lo superan, y los que el agente no logra resolver, pasan a la cola de los especialistas.*

Construimos un simulador de eventos discretos, es decir, un programa que reproduce en orden cada llegada, cada intento y cada cola. Estos son sus supuestos principales:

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

Estos valores son supuestos nuestros, no mediciones de una operación real. La relación de costo de 12 a 1 compara una atención humana con un intento de IA, no con un caso resuelto.

### Cómo es una regla

Cada regla tiene tres ajustes por severidad, es decir, nueve números en total:

- **Umbral** (θ): el puntaje mínimo de confianza que necesita el agente para intentar.
- **Ajuste por cola** (α): cuánto se mueve ese umbral a medida que se llena la cola humana.
- **Intentos** (r): cuántas veces puede intentar el agente antes de derivar.

Cuando llega el ticket *i* de severidad *s*, el agente lo intenta solo si su puntaje alcanza el umbral efectivo:

$$
\theta^{\mathrm{ef}} = \mathrm{clip}(\theta_s + \alpha_s \rho, 0.40, 0.99)
$$

donde ρ va de 0 (nadie espera) a 1 (12 o más tickets en espera).

### Qué optimizamos

Buscamos bajar dos cosas a la vez. La primera es el costo promedio por ticket: intentos de IA (*n*), trabajo humano (*y*) y multas cuando el tiempo de resolución *W* supera el plazo τ. La segunda es el riesgo, que es el promedio de errores silenciosos (*e*) ponderado por el daño *w* de cada severidad. Es decir, un error crítico pesa 10 y uno de severidad baja pesa 1:

$$
f_1 = \frac{1}{N} \sum_{i=1}^{N} \left( 0.5 n_i + 6 y_i + P_{s_i} \mathbf{1}[W_i > \tau_{s_i}] \right)
$$

$$
f_2 = \frac{1}{N} \sum_{i=1}^{N} w_{s_i} e_i
$$

Además, una regla es válida solo si al menos 95% de los tickets críticos se cierra dentro de su plazo.

## Cómo busca reglas el algoritmo

![Ciclo de cuatro pasos: generar, simular, seleccionar y combinar.](figuras/fig2_search_es.png)

***Figura 2.** Una generación de la búsqueda. Cada tarjeta representa una regla y sus barras, los tres ajustes. El diagrama muestra la configuración de referencia.*

Usamos NSGA-II [11], un algoritmo evolutivo estándar para problemas con objetivos en conflicto. Se puede ver como un torneo por rondas:

1. Genera un grupo de reglas.
2. Simula cada una y mide su costo y su riesgo.
3. Conserva las que logran los mejores equilibrios.
4. Las combina, les hace pequeños cambios y vuelve a empezar.

Dentro de una corrida, todas las reglas enfrentan exactamente los mismos tickets simulados. Así las diferencias vienen de la regla y no de la suerte. El experimento principal tiene 135 corridas: nueve configuraciones del algoritmo, con 15 semillas aleatorias cada una y 3.000 evaluaciones por corrida.

Comparamos las reglas evolutivas con dos referencias:

- **Regla experta:** un umbral de 0,80 para toda severidad, que baja hasta 0,60 cuando la cola se llena.
- **Umbrales únicos:** 180 combinaciones de un umbral común y un número de intentos común.

## Resultados

### Menor costo con el mismo riesgo

![Las reglas evolutivas cuestan menos que los umbrales únicos con el mismo riesgo en casi todo el rango.](figuras/fig3_tradeoff_es.png)

***Figura 3.** Cada punto de una línea es una regla; más abajo y a la izquierda es mejor. Los círculos marcan la regla más barata de cada una de las 15 corridas de referencia con riesgo no mayor que el de la experta. Medido en los 10 escenarios de selección.*

Para resumir qué tan buenos son los equilibrios de un conjunto de reglas usamos el hipervolumen (más alto es mejor). En las 135 corridas fue mayor que el de las 180 reglas de umbral único (0,789). Cada corrida encontró además al menos una regla con menor costo y menor riesgo que la regla experta.

Para que la comparación sea justa, tomamos de cada una de las 15 corridas de referencia la regla más barata cuyo riesgo no superaba el de la regla experta. Luego congelamos esas 15 reglas y las medimos en 30 escenarios nuevos:

| Promedio en 30 escenarios nuevos | Regla experta | Mejor umbral único | Reglas evolutivas (media de 15) |
|---|---|---|---|
| Costo por ticket | 3,40 | 3,44 | **2,75** |
| Riesgo ponderado | 0,097 | 0,094 | **0,089** |
| Tickets derivados | 48,9% | 49,6% | 36,1% |
| Tickets que encuentran cola | 27,9% | 33,5% | 17,1% |
| Errores silenciosos, toda severidad | 3,6% | 3,6% | 6,0% |
| Críticos dentro del plazo | 96,9% | 96,9% | 96,4% |

Las 15 reglas fueron más baratas y menos riesgosas que la regla experta. En los 10 escenarios usados para elegirlas la reducción fue de 20,5%, y en los nuevos fue de 19,2%, así que la selección era solo un poco optimista. Afinar un umbral único no mejoró a la regla experta.

### Qué regla aprendió

![Umbrales promedio: 0,94 crítico, 0,79 medio y 0,46 bajo, frente a 0,80 de la regla experta.](figuras/fig4_thresholds_es.png)

***Figura 4.** Puntaje de confianza mínimo por severidad en las 15 reglas elegidas, antes del ajuste por cola. Punto: promedio. Barra: del mínimo al máximo.*

Al algoritmo no le dijimos que tuviera más cuidado con los tickets críticos. Solo sabía que sus errores pesan más. Aun así, en las 15 reglas el umbral crítico fue siempre el mayor y el de severidad baja fue siempre el menor. Los valores exactos varían entre corridas, así que importa más el orden que los decimales.

Hay que tener cuidado con estos números, ya que son puntos de corte sobre un puntaje sintético. Un umbral de 0,94 no significa 94% de aciertos, y no se debe copiar a producción.

### A dónde van los errores

![Errores silenciosos: crítico de 0,41 a 0,04, medio de 1,2 a 1,3, bajo de 2,0 a 4,7.](figuras/fig5_silent_errors_es.png)

***Figura 5.** Errores silenciosos por cada 100 tickets que ingresan, por severidad, en 30 escenarios nuevos. Se cuentan antes de aplicar los pesos de daño.*

Los errores silenciosos en tickets críticos bajan de 0,41 a 0,04 por cada 100 tickets. En los de severidad baja suben de 2,0 a 4,7. En total, pasan de 3,6 a 6,0.

¿Aceptaría este cambio? Esta es mi posición:

> No aceptaría una reducción de costos solo porque baja el costo, porque estoy subiendo la cantidad de errores. La aceptaría si al menos se mantiene el riesgo, aunque es mejor si disminuye.
>
> *Gabriel Villayzán*

Entonces, ¿se mantiene el riesgo? En nuestro caso base, sí. El riesgo ponderado baja de 0,097 a 0,089, porque los errores que se agregan son de poco daño y los que se evitan son los más graves. Pero esto depende de cuánto pesa cada error. Con pesos más parejos (5, 2 y 1 en lugar de 10, 3 y 1), el riesgo de estas mismas reglas queda 16% por encima del de la regla experta, y ya no cumplirían esta condición. Por eso, antes de usar una regla así, el negocio tiene que definir cuánto daño hace cada tipo de error.

### Qué ajustes ayudaron

![Costo: experta 3,40, umbral por severidad 3,06, más reintentos 2,73, más ajuste por cola 2,75.](figuras/fig6_levers_es.png)

***Figura 6.** Costo simulado por ticket al sumar ajustes a las 15 reglas, en 30 escenarios nuevos. Las reglas no se volvieron a optimizar al quitar ajustes.*

Quitamos ajustes a las 15 reglas para ver qué aporta cada uno:

- **Umbrales por severidad, con un solo intento:** bajaron el costo 10% y dieron el menor riesgo (0,075).
- **Reintentos:** llevaron la reducción a 20%, pero consumieron parte de ese margen de riesgo (0,090).
- **Ajuste por cola:** no aportó nada medible.

Lo último nos sorprendió, porque en el modelo de Wang y Rachev [12] la mejor política tolera más riesgo de automatización cuando crece la cola humana. Nuestro resultado no contradice el suyo. Con demanda estable, las buenas reglas mantienen corta la cola, así que hay poco ante lo cual reaccionar. En el conjunto completo de reglas evolutivas, quitar este ajuste cambió el costo 0,03% en la mediana, aunque llegó a 8,4% en el percentil 90, entre las reglas que derivan mucho.

### ¿Se sostiene si nuestros supuestos están mal?

![Reducciones de costo de 10 a 22 por ciento en nueve escenarios.](figuras/fig7_robustness_es.png)

***Figura 7.** Cambio promedio del costo de las 15 reglas frente a la regla experta al cambiar un supuesto. La barra punteada indica un riesgo ponderado claramente mayor que el de la experta.*

Cambiamos un supuesto a la vez y medimos las mismas 15 reglas, sin volver a optimizarlas. La reducción de costo se mantuvo entre 14% y 22% en siete de las ocho alternativas. Hay dos casos que merecen atención:

- **Demanda 20% mayor.** La reducción cae a 10%, y 3 de las 15 reglas salen más caras que la regla experta. Es decir, una regla ajustada para un nivel de demanda se debe revisar cuando la demanda cambia.
- **Pesos de error más parejos (5, 2 y 1).** El costo es el mismo, pero el riesgo ponderado sube 16% frente a la regla experta, como vimos antes.

### Qué configuración del algoritmo importa

![Hipervolumen medio de 0,819 con 20 reglas, 0,841 con 60 y 0,846 con 120.](figuras/fig8_population_es.png)

***Figura 8.** Hipervolumen por tamaño de población. Cada punto es una corrida y la línea negra es el promedio de 15 corridas. El eje vertical no parte de cero.*

Variamos el tamaño de población, el cruce, la mutación y el índice de distribución, uno a la vez. Solo el tamaño de población tuvo un efecto estadísticamente significativo en el hipervolumen (Kruskal-Wallis, H = 33,8, p = 4,6 × 10⁻⁸; p ≥ 0,11 en los demás). Con el mismo presupuesto, 120 reglas candidatas por generación funcionaron mejor que 60 o 20.

### ¿Hacía falta un algoritmo evolutivo?

La respuesta corta: para obtener la mayor parte del ahorro, no. Para encontrar mejores opciones con menos simulaciones, sí ayuda.

**Qué comparamos.** Usamos tres formas de buscar reglas. Cada una podía probar 3.000 reglas, con los mismos escenarios y las mismas 15 semillas:

- **Búsqueda aleatoria:** prueba reglas al azar.
- **Grilla:** prueba en orden 10 umbrales por severidad, con un número de intentos común.
- **NSGA-II:** usa lo que aprendió en cada ronda para decidir qué probar después.

| Método de búsqueda | Hipervolumen | Costo en escenarios nuevos | Reducción frente a la regla experta |
|---|---|---|---|
| Búsqueda aleatoria en los nueve ajustes | 0,842 | 2,68 | 21,3% |
| Grilla: 10 umbrales por severidad, número de intentos común | 0,844 | 2,69 | 20,9% |
| NSGA-II, configuración de referencia | **0,848** | **2,65** | **22,1%** |

![NSGA-II se mantiene sobre la búsqueda aleatoria en todos los presupuestos y termina sobre la grilla.](figuras/fig9_search_methods_es.png)

***Figura 9.** Hipervolumen promedio de 15 semillas a medida que cada método simula más reglas. La grilla solo tiene sentido con su presupuesto completo. El eje vertical no parte de cero.*

**Qué significa.** Las tres formas de buscar llegan a un ahorro parecido, entre 21% y 22%. Lo que tienen en común es que permiten un umbral distinto por severidad, y de ahí viene la mayor parte de la mejora. Un umbral único, aun afinado, no la logra.

La ventaja del algoritmo evolutivo es moderada y está en dos puntos. Primero, ofrece una mejor curva de opciones de costo y riesgo. Segundo, llega antes: con 1.200 reglas igualó lo que la búsqueda aleatoria logró con 3.000, es decir, 60% menos simulaciones.

**Cuándo usar cada uno:**

- **Con pocas categorías,** como las tres de este trabajo, empezaríamos con umbrales por severidad y una grilla. Es más simple y casi igual de bueno.
- **Con más categorías, colas compartidas o varias metas,** usaríamos el algoritmo evolutivo. La grilla se multiplica por diez con cada categoría que tenga su propio umbral, y con seis categorías ya serían tres millones de reglas. Aquí esperaríamos una ventaja mayor, aunque no lo probamos.

**Detalle estadístico.** La curva de NSGA-II fue mejor que la de la búsqueda aleatoria en 14 de 15 semillas (Wilcoxon, p = 0,008) y mejor que la de la grilla en 13 de 15 (p = 0,055). Para la regla puntual a riesgo controlado, la ventaja en costo frente a la búsqueda aleatoria fue de cerca de 1% y no fue estadísticamente significativa (p = 0,064).

**Por qué aquí dice 22% y arriba 19%.** En esta comparación cada método conserva todas las buenas reglas que probó. En el experimento principal, NSGA-II conserva solo su población final de 60. Mantenemos 19% como cifra principal porque es el resultado del diseño original.

## Qué le diría a un gerente

*Por Gabriel Villayzán*

Le diría que puede explorar y aplicar este enfoque, y que quizás no lo haga cambiar su rutina en producción, pero sí puede darle insights importantes sobre su carga actual, y que puede ayudar con la planificación a largo plazo (FinOps) de su solución de IA (escalamiento humano).

El dueño del umbral debe ser el responsable de la mesa de ayuda (helpdesk) o el experto de ese proceso, ya que será quien evaluará el riesgo y decidirá cambiarlo, con un monitoreo adecuado, revisión periódica y registro.

### Qué llevaríamos a un comité de IA

Estas recomendaciones son nuestra lectura de los resultados. La simulación no las demuestra.

1. **Darle un dueño al umbral.** Moverlo cambia el costo y el riesgo. Es consistente con el marco de gestión de riesgos de IA del NIST, que pide roles claros, revisión periódica y monitoreo después del despliegue [13].
2. **Medir el costo por caso bien resuelto.** La FinOps Foundation recomienda seguir el costo por resultado exitoso en lugar de mirar solo los tokens [14]. Nuestra simulación mide el costo por ticket que ingresa, que es un primer paso.
3. **Auditar lo que el agente cierra.** Un tablero basado en cierres y reclamos puede ocultar los errores silenciosos. Una muestra aleatoria por severidad, revisada por una persona, permite estimarlos.
4. **Pedir la curva, no un número.** Así quienes responden por el riesgo pueden elegir un punto de equilibrio.

### Cómo probarlo con tus propios datos

1. **Reúne cinco insumos** de tickets cerrados: llegadas por severidad, tiempos de resolución, costo por intento y por caso humano, multas por plazo, y la confianza del agente junto con su resultado real.
2. **Audita una muestra de casos cerrados** para estimar cuántos errores nadie reporta. Es el insumo menos conocido y uno de los más importantes.
3. **Empieza simple.** Primero separa los umbrales por severidad. Si con eso basta, detente ahí.
4. **Busca con simulación** cuando haya más categorías, colas compartidas o varias metas.
5. **Prueba en modo sombra**, donde la regla recomienda sin actuar, antes de darle tickets reales.

## Limitaciones

- **Datos sintéticos.** Los costos, las tasas de detección y los puntajes de confianza son supuestos. No encontramos datos públicos comparables para validar el 60% de detección.
- **La severidad ya viene en el modelo.** El simulador supone que los errores en tickets críticos pesan más. Los resultados muestran qué reglas funcionan bajo ese supuesto, no el tamaño de la mejora en una empresa real.
- **El costo simulado no es caja.** Los seis especialistas siguen ahí. Derivar menos libera capacidad, pero no reduce por sí solo la planilla.
- **Humanos perfectos.** En el modelo los especialistas nunca se equivocan, lo que favorece derivar.
- **Demanda y calibración estables.** No probamos picos repentinos ni cambios en la confiabilidad del agente.
- **Pocos optimizadores comparados.** Comparamos NSGA-II con búsqueda aleatoria y con una grilla, no con optimización bayesiana ni aprendizaje por refuerzo. No garantiza reglas óptimas.

El siguiente paso es repetir el ejercicio con datos reales de tickets y picos de demanda.

## Código y reproducibilidad

El simulador, el experimento y los resultados están en la carpeta [`codigo/`](codigo/). Repetir las 15 corridas de referencia reprodujo exactamente los hipervolúmenes publicados.

**Contribuciones.** Gabriel Villayzán colaboró en el desarrollo y la redacción del artículo. Adolfo Molina y Bastian Campos participaron en el proyecto de curso original.

**Uso de IA.** Gabriel escribió los pasajes que llevan su nombre, con ajustes menores de un asistente de IA (Claude). El asistente redactó el resto del texto siguiendo su estilo, lo tradujo al inglés y apoyó en el código y las figuras. Los autores dirigieron el trabajo y son responsables del contenido.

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

An AI agent handles the first line of a help desk. For each ticket it has to decide whether to try to solve it or escalate it to a human specialist. The simplest way is to use a single confidence threshold for all tickets. In this work we simulated a help desk with limited human capacity and used an evolutionary algorithm to search for a better rule.

- **What we achieved.** The rules we found cut the simulated cost per ticket by 19% (from 3.40 to 2.75) against an expert rule, without raising severity-weighted risk. We measured this on 30 new scenarios that were not used to search for or choose the rules.
- **How they do it.** They ask for more confidence where a mistake does more harm: about 0.94 for critical tickets, 0.79 for medium and 0.46 for low severity.
- **What we pay in exchange.** Silent errors on critical tickets fall about tenfold, but the total rises from 3.6 to 6.0 per 100 tickets, because more errors are accepted on low-severity tickets.
- **What the evolutionary algorithm adds.** With the same budget it beat a random search and a manual grid, although by a modest margin. Most of the improvement comes from treating each severity differently.
- **What its limits are.** All the data is synthetic, and if demand grows by 20% the gain drops by half. It helps to understand what a good rule looks like. It is not a savings forecast.

Code, results and a Spanish version of this article are available on [GitHub](https://github.com/Gabovillayzan/escalamientoHumanoIAEvolutivo) under the MIT license.

## Why I looked at this problem

*By Gabriel Villayzán*

Because of my profile, I am focused on governance, platform management, and capacity management and optimization. It was there, looking at FinOps topics and as part of the Bio-inspired Systems course, that we were asked for a project, and I decided to research this area to apply it directly to my work. I know it has limitations, but as I did not find much scientific literature about it, I found a good niche that is worth exploring.

## The problem: two ways to get it wrong

*By Gabriel Villayzán*

When we escalate to a human very few times, it can happen that some problems are never identified, the so-called "silent errors". But if we escalate a lot to the human specialists, we can saturate them and create a bottleneck, and end up with breaches, longer deadlines, etc. What we are looking for is a balance.

### An illustrative example

Let's imagine that two tickets arrive at almost the same time: a forgotten password and a critical system that is down. In both, the AI has a confidence of 0.85.

- **With a single threshold of 0.80,** the AI tries to solve both. If it gets the password wrong, the user is annoyed and writes again. If it gets the critical system wrong and nobody reports it, the ticket is closed and the problem is still there. That is a silent error.
- **With a single threshold of 0.95,** both tickets go to the specialists. Now a password takes the time of a person who was needed somewhere else, and the queue starts to grow.
- **With a threshold by severity,** the critical system goes to a person and the AI tries the password. This is the idea we explore.

In our scenario, sending every ticket to people would require about 1.38 times their capacity, so escalating everything is not an option.

Escalating according to risk and human capacity is not something new. There is a line of research called *learning to defer* that studies when a model should hand a decision to an expert, including experts with limited workload [1] and queues of human reviewers [2, 3]. Our contribution is applied: we take a known optimization method and use it to search for rules that an operations manager can read, considering severity, service levels, retries and the errors that nobody detects at the same time.

## Why an evolutionary algorithm

### How thresholds are usually set

Some practical guides suggest confidence ranges by type of topic [4]. Another option is a formula: escalate when the expected cost of an error is higher than the cost of asking a person [5]. The formula is a good starting point and we recommend it for simple cases. Its limitation is that it looks at one ticket at a time, while in a queue all the tickets are connected: each case sent to a person delays the next one.

| | Threshold set by hand or by formula | Evolved rules (this work) |
|---|---|---|
| How it is set | Judgment, guide or cost ratio | 3,000 simulated rules per run |
| What it considers | Confidence and, at best, the cost of an error | Severity, queue, retries and service levels together |
| What it delivers | One value | A curve of cost and risk options |
| What it needs | Little data, minutes of work | A simulator with credible assumptions |

### Why this problem is a good fit

- **There are two goals that collide.** Lowering the cost can raise the risk, so there is no single best rule. The algorithm works with a population of rules and can cover the whole cost and risk curve in one run.
- **There is no formula or gradient that helps.** Penalties switch on when a deadline is missed and the queue reacts to every decision. The algorithm only needs to simulate a rule and compare the result.
- **The settings depend on each other.** All severities share the same six specialists, so tuning each threshold separately can mislead.
- **The result can be read.** It is nine numbers that a committee can review, not a black-box model.

It is also cheap to run: about 70 seconds per run on one CPU core, with no GPU and no calls to a language model.

## What surprised me

*By Gabriel Villayzán*

I was surprised that there is not much scientific literature about this, and that motivated me. Then came the positive comments from the professor about the work, because exploring this evolutionary algorithm to apply it to FinOps, explicitly the topic of escalation from AI to a human, is not very explored. I validated it with several tools (Perplexity, Gemini, Claude) and found that it is indeed a good topic that is worth exploring.

### What a quick search shows

Evolutionary algorithms are well established for infrastructure cost optimization problems, for example to assign cloud services to virtual machines [6]. Under the FinOps name they appear much less. On December 22, 2026 we searched titles and abstracts in OpenAlex, an open index of research:

- About 600 works mention FinOps.
- Only nine of them also matched *evolutionary*, *genetic*, *NSGA-II* or *bio-inspired*.
- After reading titles and abstracts, five were relevant, and all five are about cloud infrastructure. One of them uses NSGA-II only as a baseline and reports a much faster specialized method [7].

The closest studies come from other fields. NSGA-II has been used to tune thresholds that route requests between language models [8] and to optimize handovers between the resources of a business process [9]. Montanari et al. control a queue shared by AI and humans with online learning, without evolution [10].

We did not find a study that uses an evolutionary algorithm to decide when an AI agent should hand the case to a person and that also counts undetected errors. This was a quick search in one index, plus web searches, and not a systematic review. That is why we present it as a gap worth exploring.

## The simulated help desk

![Critical, medium and low tickets reach an escalation rule that sends them to the AI agent or to six specialists.](figuras/fig1_routing_en.png)

***Figure 1.** Path of a ticket. The escalation rule compares the agent's confidence score with a threshold. Tickets below it, and those the agent fails to solve, join the specialists' queue.*

We built a discrete-event simulator, that is, a program that plays out every arrival, attempt and queue in order. These are its main assumptions:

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

These values are our own assumptions, not measurements from a real operation. The 12 to 1 cost ratio compares one human resolution with one AI attempt, not with one resolved case.

### What a rule looks like

Each rule has three settings per severity, that is, nine numbers in total:

- **Threshold** (θ): the minimum confidence score the agent needs to try.
- **Queue adjustment** (α): how much that threshold moves as the human queue fills up.
- **Attempts** (r): how many times the agent can try before it escalates.

When ticket *i* of severity *s* arrives, the agent tries it only if its score reaches the effective threshold:

$$
\theta^{\mathrm{eff}} = \mathrm{clip}(\theta_s + \alpha_s \rho, 0.40, 0.99)
$$

where ρ goes from 0 (nobody waiting) to 1 (12 or more tickets waiting).

### What we optimize

We want to lower two things at the same time. The first is the average cost per ticket: AI attempts (*n*), human work (*y*) and penalties when the resolution time *W* exceeds the service level τ. The second is risk, which is the average of silent errors (*e*) weighted by the harm *w* of each severity. That is, a critical error weighs 10 and a low-severity one weighs 1:

$$
f_1 = \frac{1}{N} \sum_{i=1}^{N} \left( 0.5 n_i + 6 y_i + P_{s_i} \mathbf{1}[W_i > \tau_{s_i}] \right)
$$

$$
f_2 = \frac{1}{N} \sum_{i=1}^{N} w_{s_i} e_i
$$

Also, a rule is valid only if at least 95% of critical tickets are closed within their service level.

## How the algorithm searches for rules

![Cycle of four steps: generate, simulate, select and combine.](figuras/fig2_search_en.png)

***Figure 2.** One generation of the search. Each card stands for a rule and its bars for the three settings. The diagram shows the reference configuration.*

We used NSGA-II [11], a standard evolutionary algorithm for problems with conflicting objectives. It can be seen as a tournament in rounds:

1. It generates a group of rules.
2. It simulates each one and measures its cost and its risk.
3. It keeps the ones with the best trade-offs.
4. It combines them, makes small changes and starts again.

Within a run, all the rules face exactly the same simulated tickets. This way the differences come from the rule and not from luck. The main experiment has 135 runs: nine configurations of the algorithm, with 15 random seeds each and 3,000 evaluations per run.

We compared the evolved rules with two references:

- **Expert rule:** a threshold of 0.80 for every severity, which drops to 0.60 as the queue fills up.
- **Single thresholds:** 180 combinations of one common threshold and one common number of attempts.

## Results

### Lower cost at the same risk

![Evolved rules cost less than single thresholds at the same risk across most of the range.](figuras/fig3_tradeoff_en.png)

***Figure 3.** Every point on a line is a rule; down and to the left is better. Circles mark the cheapest rule of each of the 15 reference runs with no more risk than the expert rule. Measured on the 10 selection scenarios.*

To summarize how good the trade-offs of a set of rules are, we use the hypervolume (higher is better). In all 135 runs it was higher than that of the 180 single-threshold rules (0.789). Each run also found at least one rule with lower cost and lower risk than the expert rule.

To make the comparison fair, we took from each of the 15 reference runs the cheapest rule whose risk did not exceed that of the expert rule. Then we froze those 15 rules and measured them on 30 new scenarios:

| Average on 30 new scenarios | Expert rule | Best single threshold | Evolved rules (mean of 15) |
|---|---|---|---|
| Cost per ticket | 3.40 | 3.44 | **2.75** |
| Weighted risk | 0.097 | 0.094 | **0.089** |
| Tickets escalated | 48.9% | 49.6% | 36.1% |
| Tickets that find a queue | 27.9% | 33.5% | 17.1% |
| Silent errors, all severities | 3.6% | 3.6% | 6.0% |
| Critical tickets on time | 96.9% | 96.9% | 96.4% |

All 15 rules were cheaper and less risky than the expert rule. On the 10 scenarios used to choose them the reduction was 20.5%, and on the new ones it was 19.2%, so the selection was only slightly optimistic. Tuning a single threshold did not improve on the expert rule.

### What rule it learned

![Thresholds average 0.94 for critical, 0.79 for medium and 0.46 for low severity, against 0.80 in the expert rule.](figuras/fig4_thresholds_en.png)

***Figure 4.** Minimum confidence score by severity in the 15 selected rules, before any queue adjustment. Dot: mean. Bar: minimum to maximum.*

We did not tell the algorithm to be more careful with critical tickets. It only knew that their errors weigh more. Even so, in all 15 rules the critical threshold was always the highest and the low-severity one was always the lowest. The exact values vary between runs, so the order matters more than the decimals.

We have to be careful with these numbers, since they are cut-off points on a synthetic score. A threshold of 0.94 does not mean 94% accuracy, and it should not be copied into production.

### Where the errors go

![Silent errors: critical 0.41 to 0.04, medium 1.2 to 1.3, low 2.0 to 4.7.](figuras/fig5_silent_errors_en.png)

***Figure 5.** Silent errors per 100 incoming tickets, by severity, on 30 new scenarios. They are counted before applying the harm weights.*

Silent errors on critical tickets fall from 0.41 to 0.04 per 100 tickets. On low-severity tickets they rise from 2.0 to 4.7. In total, they go from 3.6 to 6.0.

Would I accept this change? This is my position:

> I would not accept a cost reduction only because the cost goes down, because I am increasing the number of errors. I would accept it if at least the risk stays the same, although it is better if it decreases.
>
> *Gabriel Villayzán*

So, does the risk stay the same? In our base case, yes. Weighted risk falls from 0.097 to 0.089, because the errors that are added do little harm and the ones that are avoided are the most serious. But this depends on how much each error weighs. With flatter weights (5, 2 and 1 instead of 10, 3 and 1), the risk of these same rules ends up 16% above the expert rule, and they would no longer meet this condition. That is why, before using a rule like this, the business has to define how much harm each type of error does.

### Which settings helped

![Cost: expert 3.40, thresholds by severity 3.06, plus retries 2.73, plus queue adjustment 2.75.](figuras/fig6_levers_en.png)

***Figure 6.** Simulated cost per ticket as settings are added to the 15 rules, on 30 new scenarios. The rules were not optimized again after removing settings.*

We removed settings from the 15 rules to see what each one adds:

- **Thresholds by severity, with a single attempt:** they cut the cost by 10% and gave the lowest risk (0.075).
- **Retries:** they took the reduction to 20%, but used up part of that risk margin (0.090).
- **Queue adjustment:** it added nothing measurable.

The last one surprised us, because in the model of Wang and Rachev [12] the best policy tolerates more automation risk when the human queue grows. Our result does not contradict theirs. With steady demand, good rules keep the queue short, so there is little to react to. Across the whole set of evolved rules, removing this adjustment changed the cost by a median of 0.03%, although it reached 8.4% at the 90th percentile, among the rules that escalate a lot.

### Does it hold if our assumptions are wrong?

![Cost reductions from 10 to 22 percent across nine scenarios.](figuras/fig7_robustness_en.png)

***Figure 7.** Average change in cost of the 15 rules against the expert rule when one assumption changes. A dashed bar means clearly higher weighted risk than the expert rule.*

We changed one assumption at a time and measured the same 15 rules, without optimizing them again. The cost reduction stayed between 14% and 22% in seven of the eight alternatives. There are two cases that deserve attention:

- **Demand 20% higher.** The reduction falls to 10%, and 3 of the 15 rules become more expensive than the expert rule. That is, a rule tuned for one level of demand should be reviewed when demand changes.
- **Flatter error weights (5, 2 and 1).** The cost is the same, but weighted risk rises 16% against the expert rule, as we saw before.

### Which algorithm settings matter

![Mean hypervolume 0.819 with 20 rules, 0.841 with 60 and 0.846 with 120.](figuras/fig8_population_en.png)

***Figure 8.** Hypervolume by population size. Each dot is one run and the black line is the mean of 15 runs. The vertical axis does not start at zero.*

We varied population size, crossover, mutation and the distribution index, one at a time. Only population size had a statistically significant effect on hypervolume (Kruskal-Wallis, H = 33.8, p = 4.6 × 10⁻⁸; p ≥ 0.11 for the others). With the same budget, 120 candidate rules per generation worked better than 60 or 20.

### Was an evolutionary algorithm needed?

The short answer: to get most of the saving, no. To find better options with fewer simulations, it does help.

**What we compared.** We used three ways to search for rules. Each one could try 3,000 rules, with the same scenarios and the same 15 seeds:

- **Random search:** tries rules at random.
- **Grid:** tries 10 thresholds per severity in order, with a common number of attempts.
- **NSGA-II:** uses what it learned in each round to decide what to try next.

| Search method | Hypervolume | Cost on new scenarios | Reduction against the expert rule |
|---|---|---|---|
| Random search over the nine settings | 0.842 | 2.68 | 21.3% |
| Grid: 10 thresholds per severity, common number of attempts | 0.844 | 2.69 | 20.9% |
| NSGA-II, reference configuration | **0.848** | **2.65** | **22.1%** |

![NSGA-II stays above random search at every budget and ends above the grid.](figuras/fig9_search_methods_en.png)

***Figure 9.** Average hypervolume over 15 seeds as each method simulates more rules. The grid only makes sense with its full budget. The vertical axis does not start at zero.*

**What it means.** The three ways of searching reach a similar saving, between 21% and 22%. What they have in common is that they allow a different threshold per severity, and most of the improvement comes from there. A single threshold, even when tuned, does not achieve it.

The advantage of the evolutionary algorithm is modest and shows up in two points. First, it offers a better curve of cost and risk options. Second, it gets there sooner: with 1,200 rules it matched what the random search achieved with 3,000, that is, 60% fewer simulations.

**When to use each one:**

- **With few categories,** like the three in this work, we would start with thresholds by severity and a grid. It is simpler and almost as good.
- **With more categories, shared queues or several goals,** we would use the evolutionary algorithm. The grid multiplies by ten with each category that has its own threshold, and with six categories it would already be three million rules. Here we would expect a larger advantage, although we did not test it.

**Statistical detail.** The NSGA-II curve was better than that of random search in 14 of 15 seeds (Wilcoxon, p = 0.008) and better than that of the grid in 13 of 15 (p = 0.055). For the single rule at controlled risk, the cost advantage over random search was about 1% and was not statistically significant (p = 0.064).

**Why it says 22% here and 19% above.** In this comparison each method keeps every good rule it tried. In the main experiment, NSGA-II keeps only its final population of 60. We keep 19% as the main figure because it is the result of the original design.

## What I would tell a manager

*By Gabriel Villayzán*

I would tell them that they can explore and apply this approach, and that maybe it will not make them change their routine in production, but it can give them important insights about their current load, and it can help with the long-term planning (FinOps) of their AI solution (human escalation).

The owner of the threshold should be the person responsible for the help desk or the expert in that process, since they will be the one who evaluates the risk and decides to change it, with adequate monitoring, periodic review and a record of changes.

### What we would take to an AI committee

These recommendations are our reading of the results. The simulation does not prove them.

1. **Give the threshold an owner.** Moving it changes the cost and the risk. This is consistent with the NIST AI Risk Management Framework, which asks for clear roles, periodic review and monitoring after deployment [13].
2. **Measure the cost per correctly resolved case.** The FinOps Foundation recommends tracking cost per successful outcome instead of looking only at tokens [14]. Our simulation measures cost per incoming ticket, which is a first step.
3. **Audit what the agent closes.** A dashboard based on closed tickets and complaints can hide silent errors. A random sample by severity, reviewed by a person, makes it possible to estimate them.
4. **Ask for the curve, not for a number.** This way the people accountable for risk can choose a balance point.

### How to try it with your own data

1. **Collect five inputs** from closed tickets: arrivals by severity, resolution times, cost per attempt and per human case, service level penalties, and the agent's confidence together with its real outcome.
2. **Audit a sample of closed cases** to estimate how many errors nobody reports. It is the least known input and one of the most important.
3. **Start simple.** First separate the thresholds by severity. If that is enough, stop there.
4. **Search with simulation** when there are more categories, shared queues or several goals.
5. **Test in shadow mode**, where the rule recommends without acting, before giving it real tickets.

## Limitations

- **Synthetic data.** Costs, detection rates and confidence scores are assumptions. We found no comparable public data to validate the 60% detection rate.
- **Severity is already in the model.** The simulator assumes that errors on critical tickets weigh more. The results show which rules work under that assumption, not the size of the improvement in a real company.
- **Simulated cost is not cash.** The six specialists are still there. Escalating less frees capacity, but does not reduce payroll by itself.
- **Perfect humans.** In the model the specialists never make mistakes, which favors escalation.
- **Steady demand and calibration.** We did not test sudden peaks or changes in the agent's reliability.
- **Few optimizers compared.** We compared NSGA-II with random search and a grid, not with Bayesian optimization or reinforcement learning. It does not guarantee optimal rules.

The next step is to repeat the exercise with real ticket data and peaks of demand.

## Code and reproducibility

The simulator, the experiment and the result files are in the [`codigo/`](codigo/) folder. Repeating the 15 reference runs reproduced the published hypervolumes exactly.

**Contributions.** Gabriel Villayzán contributed to the development and writing of the article. Adolfo Molina and Bastian Campos participated in the original course project.

**Use of AI.** Gabriel wrote the passages that carry his name in Spanish, with minor edits by an AI assistant (Claude). The assistant drafted the rest of the text following his style, translated it into English and helped with the code and figures. The authors directed the work and are responsible for the content.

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

