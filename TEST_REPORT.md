# Verificación técnica

## Linux con laboratorio · f643d2d

[Construcción y publicación](https://github.com/Dirix24/Daras-IA/actions/runs/49466021285). Se superaron 69 pruebas locales. En la copia extraída del ZIP local el primer proceso de autoprueba terminó con código 143 después de Vosk. Al repetir la misma orden se completaron las 19 comprobaciones con salida cero. El proceso de GitHub ejecutó también la prueba del binario extraído. Se cotejaron las huellas de los pesos.

- Se abrió una copia aislada con doble clic automatizado en Thunar. Se comprobó la ruta del ejecutable propietario de Primer inicio y de DARAS AI, además de la creación de la base. No se necesitó navegador.
- En otra copia del ejecutable, con base de prueba offline, se escribieron cuatro mensajes en la ventana nativa, comprobando la escritura de cada turno antes de enviar el siguiente. El asistente guardó mecánica, propuso siete días, creó una tarea y recuperó la hora correcta. En una prueba anterior se enviaron dos mensajes juntos. La captura reveló viñetas fuera del plan, corregidas con una prueba de regresión.
- En Qt se ejecutó 456 × 29 con el modelo incluido. Dos respuestas erróneas coincidieron en 13304. El cálculo local obtuvo 13224. Se guardó la nota y tras reabrir aparecieron los seis eventos y la nota. Un ensayo que mantuvo abierto un panel de prueba oculto tras cerrar su base provocó errores de SQLite. Al repetir mediante la sección normal que libera el panel no se reprodujeron.
- En Profundo, el modelo repitió un ejemplo deficiente sobre fracciones y arrastró una cifra de Biblioteca. La segunda lectura carece de garantías de exactitud. La promoción de conocimientos sigue restringida a operaciones verificables.
- En el trabajador real del chat con red autorizada, la pregunta con cinco leyes de Newton produjo tres y dos enlaces de Wikimedia. Persistieron imprecisiones al describir la fuerza neta y los cuerpos de la tercera ley. Los enlaces no acreditan independencia. Las consultas sobre noticias de exploración espacial y un principio ficticio no hallaron fuentes suficientes y se rechazaron. No se demostró cobertura satisfactoria de noticias recientes.
- Preparación de destilación comprobada con registros sintéticos, incluyendo denegación, deduplicación, resultado incorrecto y ausencia de propuesta neuronal. Sin entrenamiento GPU real.

## Antecedentes

[Integración de Linux Core](https://github.com/Dirix24/Daras-IA/actions/runs/49378832363) · [Distribución](https://github.com/Dirix24/Daras-IA/actions/runs/49379034812)

## Reproducción desde fuentes

Usa un entorno virtual con las dependencias de escritorio y los modelos del manifiesto. Ejecuta las pruebas desde la raíz en una copia de desarrollo, nunca dentro de una base personal.

```sh
python -m unittest discover -s tests -v
python evaluacion/estabilidad.py
python evaluacion/ampliada.py resultados-nuevos.jsonl
python evaluacion/ocr.py
QT_QPA_PLATFORM=offscreen python noche.py --autoprueba
```

La fuente DejaVu Sans y los datos OCR españoles se necesitan para el ensayo de lectura impresa. El proceso de estabilidad usa una carpeta temporal junto al repositorio.

## Qué se comprobó

- 45 pruebas locales. Se ejercitaron la sesión del aula, el calendario, selección de contexto, permisos, gestión de notas, cambio de esquema, cifrado, exportación e importación. Los casos de red hostil y falta de espacio usan condiciones controladas.
- La prueba de 5.000 mensajes generó 167 bloques en dos niveles. Se recuperó un dato inicial antes y después de migrar la base a cifrado. Tras eliminar el chat y reabrir no quedó ningún turno, bloque, entrada pendiente ni resultado de búsqueda para el dato. La escritura por lote tardó 0,514 s, la primera consulta 0,905 s, migración y reapertura 0,450 s y la segunda consulta 0,0012 s. Base cifrada de 5.685.373 bytes. Es un ensayo sintético con mensajes repetitivos, no una proyección a varios años de uso.
- Inyección de error 28 en el reemplazo atómico. La prueba comprobó la vuelta al último estado persistido y que el siguiente borrado funcionaba. No se llenó el disco real ni se desconectó una unidad en plena escritura.
- Autoprueba del ejecutable sin usar datos de usuario. Ventana Qt, sesión de aula, DOCX, PDF, XLSX, PPTX, Markdown, OCR, carga de Vosk, inferencia con una nota de biblioteca, E5 y persistencia. Los libros y las diapositivas se reabren con lectores de formato. No es una prueba de fidelidad de diseño en Microsoft Office.
- En el ASUS se abrió una copia local con doble clic automatizado en Thunar. Se verificaron la ventana visible, la ruta del ejecutable del proceso y la creación de espacio.sqlite3. Se comprobó el ZIP local y el arranque en otra ruta de ensayo con espacios. Los archivos del paquete se comprueban con SHA-256. Los resultados del modelo se explican en [Evaluaciones](BENCHMARKS.md).

Quedan pendientes cortes físicos de energía, audio por micrófono y altavoces reales, pruebas de varios días, dispositivos externos, las otras plataformas en esta fase y el arranque BIOS y UEFI.

## Comprobaciones posteriores a la distribución inicial

[Pruebas multiplataforma del código](https://github.com/Dirix24/Daras-IA/actions/runs/49382813192). Se usaron 55 pruebas locales. En Windows se reprodujo un PDF sin texto recuperable con Qt offscreen. Se añadió extracción alternativa por PDFium, fuente explícita en Windows y se comprobó el ciclo en el backend nativo de Qt. La prueba conserva la exigencia de recuperar el texto original.

El ZIP local actualizado superó 13 controles al extraerse en otra ruta, incluido el formato restringido con el modelo real. Se abrieron con la revisión actual dos bases sintéticas de la versión eb4a975 con 5.000 turnos cada una, una cifrada y otra en claro. Se comprobaron historial, memoria y preferencias y que los archivos originales conservasen exactamente sus bytes.

El ensayo de estabilidad independiente generó 167 bloques de 5.000 mensajes. Escritura por lote de 0,388 s, primera consulta de 0,474 s, reapertura cifrada de 0,316 s y repetición de 0,0008 s. Tras borrar y reabrir quedaron cero registros de la conversación. La prueba del agente sustituye el dispositivo y la apertura por dobles de prueba. No prueba la conexión física.

## Linux híbrido

Las [61 pruebas de código](https://github.com/Dirix24/Daras-IA/actions/runs/49391793195) pasaron localmente y en Ubuntu, Windows y los dos destinos macOS de Actions. Solo se empaquetó Linux x86-64 en esta entrega. El [flujo de publicación](https://github.com/Dirix24/Daras-IA/actions/runs/49392030622) extrajo el ZIP en otra ruta, verificó los modelos, ejecutó la autoprueba y volvió a descargar el ZIP publicado para comprobar su SHA-256.

Se verificaron 17 controles en el ejecutable local. En Qt se pulsaron los accesos de las siete secciones, panel diario, programación, configuración, opciones, globo, barra lateral, archivados, nuevo chat, sugerencias, edición y envío. Abrir una sección no valida todas sus acciones internas. También se ensayaron agenda, proyectos, persistencia al reiniciar, búsqueda y borrado de historial en una base aislada. El ejecutable de escritorio se abrió con doble clic en Thunar y se verificó la consulta natural de una materia guardada.

Los resultados de preguntas abiertas y del segundo modelo aparecen en [Evaluaciones](BENCHMARKS.md). No se han certificado todos los botones, el audio físico, un USB real ni actualizaciones durante varios días.

En otra copia del ejecutable local se autorizó el tema «leyes de Newton» y se habilitó el guardado. La pregunta con la premisa de cinco leyes produjo tres leyes y enlaces a Wikipedia y Wikidata. Tras reiniciar en Offline, una pregunta sobre la cantidad recuperó las dos referencias almacenadas. Al pedir solo el número en letras, el modelo respondió «Tres leyes de Newton» y la aplicación añadió las referencias. Se verificó la recuperación, con una desviación de formato.
