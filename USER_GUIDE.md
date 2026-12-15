# Guía de usuario

Comienza por [preparar y actualizar la carpeta portable](PORTABLE.md). Abre Daras con doble clic. Escribe una pregunta y pulsa Intro. Con Mayús + Intro puedes añadir otra línea. El cuadrado de envío interrumpe la generación. El menú de tres puntos contiene las opciones de la conversación.

- [Organización, calendario, estudios, búsquedas, cifrado y restauración](docs/USO.md)
- [Práctica adaptativa e informes](docs/USO.md#edición-linux--aula-y-aprendizaje)
- [Panel, conversaciones, documentos y programación](docs/USO.md#linux-core--herramientas-nuevas)
- [Qué se guarda y cómo borrarlo](PRIVACY.md)

Si no se abre la ventana, comprueba el permiso de ejecución, el espacio libre y que se haya extraído todo el ZIP. Si el dispositivo está montado sin permitir ejecución, usa una ubicación autorizada. Si el chat no responde, verifica los archivos con pesos.sha256 y libera memoria. Si el micrófono no aparece, comprueba que existen arecord y la carpeta de Vosk. Si el OCR no obtiene texto, prueba un escaneo recto, bien iluminado y de mayor contraste.

## Chat híbrido y migración

Consulta los [modos de red y permisos por tema](docs/USO.md#chat-híbrido-en-linux).

- Para conservar tus datos al cambiar de versión consulta [Importación asistida](PORTABLE.md) en la guía de portabilidad.
- Para pedir una sola letra escribe «Contesta únicamente A o B.» en una línea y las opciones con A) y B) en líneas separadas.
- La lectura OCR está incluida en Linux. Para el análisis neuronal opcional se necesitan un modelo con plantilla visual compatible con MTMD y su proyector local en modelos/vision/modelo.gguf y modelos/vision/mmproj.gguf. No se incluyen ni se han probado estos pesos. Aceptar el análisis envía la imagen al modelo local y guarda en el chat normal el nombre y la respuesta. Se vuelve a cargar el modelo de texto al regresar al chat.
- Los adaptadores son opcionales. Consulta las [precauciones de entrenamiento](TRAINING.md).
