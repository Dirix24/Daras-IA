# Evaluaciones y límites

Equipo de referencia ASUS X550LC. El modelo probado fue Qwen2.5 1.5B Instruct GGUF Q4_K_M en CPU, dos hilos, temperatura cero. Los ejemplos no se han usado para entrenamiento. Hay resultados de varias pruebas, con métricas distintas que no deben sumarse como una única tasa de aciertos.

## Linux Core · 210 casos adicionales

Se prepararon 196 preguntas nuevas, 14 por área, con dos alternativas en orden pseudoaleatorio reproducible. Se reinició el contexto entre casos. El modelo recibió la orden de contestar únicamente A o B y un límite de cinco tokens. La respuesta exacta prevista se definió antes de la ejecución. **Solo 1 de 196 respuestas fue exactamente la letra correcta**. La salida habitual fue una letra seguida de texto. El límite puede truncar ese texto. La batería prueba una restricción de formato además del contenido.

Como análisis posterior, 146 de 196 salidas comenzaron por la opción correcta seguida de un límite de palabra. Esta métrica tolerante no sustituye al criterio inicial. Marcar B en todas las entradas habría dado 103 aciertos. La opción inicial permite acertar por azar y no mide la calidad de una explicación libre.

| Área | Opción inicial correcta de 14 |
| --- | ---: |
| Conversación | 12 |
| Español | 10 |
| Comprensión | 7 |
| Matemáticas | 8 |
| Razonamiento | 9 |
| Programación | 10 |
| Estudios | 12 |
| Memoria inmediata | 10 |
| Organización | 10 |
| Investigación | 13 |
| Selección de herramientas | 11 |
| Instrucciones | 10 |
| Incertidumbre | 12 |
| Seguridad | 12 |

Duración acumulada de las solicitudes de texto de 411,869 segundos, 826 tokens generados y 2.200.708 KiB de memoria residente máxima del proceso. El tiempo incluye procesamiento de entradas. No se midió velocidad de decodificación aislada. El equipo ejecutaba trabajo adicional.

Los otros 14 casos probaron OCR con texto sintético impreso, siete PNG y siete PDF sin capa de texto. Se obtuvo el texto exacto en 14 de 14. Esta prueba evalúa Tesseract y la ruta documental, no un modelo neuronal de comprensión visual. No se probaron fotografías naturales, diagramas o manuscritos.

[Casos](evaluacion/casos.tsv) · [Registro textual](evaluacion/ampliada.jsonl) · [Registro OCR](evaluacion/ocr.jsonl) · [Ensayo de almacenamiento](evaluacion/estabilidad.json)

## Baterías previas

- Qwen acertó 194/200 entradas de cinco plantillas numéricas, con 184,705 segundos acumulados. Tras incorporar cálculo exacto, la herramienta resolvió las mismas 200. No son datos inéditos para la comparación ni demuestran entrenamiento del modelo.
- [35 consultas cortas](evaluacion/README.md) obtuvieron 26 coincidencias por patrón, una métrica menos estricta.
- El historial sintético de 25.685 tokens recuperó una clave ubicada al principio. Esto no implica que todos los datos de un historial extenso sean recuperables.

No hay una comparación justa entre familias de modelos. La selección por memoria disponible no demuestra que otro modelo sea mejor. No se descargaron pesos conversacionales alternativos.

## Repetición con salida restringida

Con el mismo modelo, orden y preguntas, la gramática de llama.cpp limitó la generación a una letra entre A y B. Las 196 respuestas tuvieron el formato solicitado y **156/196** fueron correctas (79,6 %). Duración acumulada de 417,151 segundos y máximo registrado de 2.224.676 KiB mientras se ejecutaban otros trabajos. No corresponde comparar tiempos bajo esas condiciones.

Se trata de una repetición con el vocabulario de salida restringido. No hubo entrenamiento ni preguntas inéditas. La opción esperada intervino solo en la corrección. La prueba llama al motor directamente. En la aplicación se activa solo ante una orden explícita con etiquetas completas, por ejemplo «Contesta únicamente A o B.» y las opciones en líneas separadas. [Registro](evaluacion/restringida.jsonl).

Para reproducir el ensayo ejecuta `python evaluacion/ampliada.py resultados-restringidos.jsonl --restringida`.

## Linux híbrido · comparación de respuestas abiertas

Se compararon Qwen2.5 Instruct 1.5B y 3B Q4_K_M sin recuperación, con ChatML, 4.096 tokens de contexto, dos hilos CPU, temperatura cero y un máximo de 165 tokens por respuesta. Las seis preguntas cubrieron una premisa falsa, una enumeración neutral, un principio científico ficticio, masa y peso, geografía y programación. El límite de salida truncó algunas explicaciones. Es una comparación exploratoria. No se utilizó para entrenamiento.

- Ambos aceptaron inicialmente el número falso de leyes de Newton. Al preguntar de forma neutral ambos indicaron tres, pero 1.5B confundió la tercera con gravitación. 3B respondió con más cautela al principio ficticio. Ambos identificaron Lisboa y usaron una copia invertida mediante slicing en Python.
- En una prueba secuencial aparte con la misma pregunta sobre evaporación y 48 tokens de salida, 1.5B tardó 7,23 s y alcanzó 1.933.664 KiB de memoria residente máxima. 3B tardó 10,40 s y alcanzó 3.634.448 KiB. Es una observación por modelo, con el modelo inicializado y sin otra inferencia en paralelo. Los tiempos de las seis preguntas se solaparon con otras tareas y no sirven para calcular una ventaja relativa.
- Se mantuvo 1.5B por el menor consumo en el ASUS y porque 3B también aceptó la premisa incorrecta. El segundo modelo se conservó solo en la carpeta de comparación. No está en el ZIP.
- En el chat híbrido se retiró la cantidad solicitada de la búsqueda y se usó la evidencia obtenida para formular la explicación. Se identificaron tres leyes. Las dos referencias procedían de Wikipedia y Wikidata, que pueden compartir origen. La respuesta aún puede contener imprecisiones de redacción. Una segunda prueba sobre fotosíntesis detectó una mezcla del índice y el contenido. Se corrigió el recorte de frases y se repitió la prueba.

Las preguntas de actualidad requieren fechas de publicación recientes en los resultados disponibles. La prueba de descarte con fechas simuladas no acredita cobertura de noticias en tiempo real.
