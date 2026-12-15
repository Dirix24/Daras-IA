# DARAS AI · Entrega Linux híbrida

15 de diciembre de 2026 · [Código del paquete](https://github.com/Dirix24/Daras-IA/commit/dacf640de7129eaa3beab42b50377375aed044d3) · [Pruebas por plataforma](https://github.com/Dirix24/Daras-IA/actions/runs/49391793195) · [Publicación](https://github.com/Dirix24/Daras-IA/actions/runs/49392030622)

## Descarga y primer uso

**[DARAS-Linux-Portable.zip](https://github.com/Dirix24/Daras-IA/releases/download/linux-hibrido.1/DARAS-Linux-Portable.zip)** · [SHA-256 de GitHub](https://github.com/Dirix24/Daras-IA/releases/download/linux-hibrido.1/SHA256SUMS.txt). Versión de evaluación para Linux x86-64, 1.483.530.419 bytes, SHA-256 `6993696ff0ca9dbdf0d30ddf0f86de9edd1f4d9569387811c3da02bb845ccbc4`. El flujo de distribución verificó el ZIP extraído, el ejecutable y los modelos, publicó el fichero y volvió a descargarlo para comprobar el hash.

El ZIP local en outputs/Linux-Hibrido se compiló por separado en el ASUS. Mide 1.464.822.569 bytes y su SHA-256 es `52e88c2534a0f2bc01bbbb8bfecce2ef20ac07be4a08db4be67b3501f3a47703`. Usa el manifiesto del mismo canal que la descarga.

Extrae la carpeta completa con permisos de escritura y ejecución. Abre Daras con doble clic. Elige No para empezar de cero. Para conservar datos, cierra la copia anterior, guarda un respaldo y elige Sí para importar una base de confianza. El cifrado de una base nueva se activa manualmente en Seguridad y copias.

## Chat híbrido

Desde el globo autoriza temas públicos concretos. Automático decide si utilizar información guardada o consultar las fuentes permitidas. Investigación amplía la búsqueda. Offline bloquea nuevas búsquedas. El programa permite guardar y actualizar las fuentes para reutilizarlas. La eliminación de conversaciones no borra las notas independientes. Consulta la [guía](docs/USO.md#chat-híbrido-en-linux).

Las 61 pruebas de código se superaron en Ubuntu, Windows y macOS Intel y Apple Silicon. El ejecutable local superó 17 comprobaciones. Se verificaron la memoria natural, el seguimiento de una pregunta sobre la segunda ley y la corrección de la falsa premisa de cinco leyes con evidencia recuperada. La respuesta del modelo todavía puede simplificar mal algunos conceptos. En particular, una fuerza neta cambia la velocidad y el movimiento uniforme no requiere una fuerza neta. Los dos modelos probados aceptaron premisas falsas sin recuperación. Se mantuvo Qwen 1.5B por su menor consumo. [Comparación](BENCHMARKS.md) · [Alcance de las pruebas](TEST_REPORT.md).

## Resultados conservados y limitaciones

### Ensayos anteriores

- Aplicación Qt independiente, conversación Qwen offline, historial con búsqueda, permisos por conversación, E5, documentos, OCR español, agenda, tareas, proyectos y práctica adaptativa. Se conservó la interfaz y el motor. La selección de archivos ChatML utiliza RAM y batería. Solo se ensayó inferencia conversacional real con Qwen2.5 1.5B Q4_K_M.
- El programa revisa notas pendientes cada 15 minutos mientras está abierto. Puede comparar números con las mismas unidades por dominio y mantener la periodicidad de investigaciones autorizadas después de un error. Se comparan extractos. No hay verificación autónoma de hechos ni evaluación educativa abierta general.
- 55 pruebas locales. En el ejecutable extraído pasaron 13 comprobaciones de interfaz, práctica, documentos, reconocimiento óptico, carga de Vosk, inferencia con una nota, E5, formato y persistencia. El doble clic automatizado en Thunar mostró el primer inicio y la ventana del ejecutable correcto y creó la base en la carpeta de ensayo.
- Se importaron dos bases de la revisión anterior, con 5.000 mensajes cada una, una cifrada y otra en claro. Historial, preferencias y recuerdo de prueba se conservaron. Los originales quedaron idénticos byte a byte. En el ensayo separado de búsqueda y eliminación se generaron 167 bloques y no quedaron registros de la conversación al reabrir tras el borrado.
- Qwen obtuvo originalmente 194/200 en aritmética. La calculadora local resolvió las 200. En las 196 preguntas repetidas con generación restringida, 196 respetaron el formato y 156 fueron correctas, frente a una respuesta exacta y 146 letras iniciales correctas en el ensayo original. Se modificó la decodificación, sin reentrenar. El OCR previo acertó 14/14 textos sintéticos. Estos resultados no miden inteligencia general.
- Se comprobó exportación y carga de 112 matrices LoRA neutras en llama.cpp. Una generación determinista coincidió antes, durante y después. El ensayo acredita la reversión. No acredita mejora por entrenamiento ni conversión de un checkpoint entrenado.

### Verificación de la revisión anterior

Las 55 pruebas pasaron en el ASUS, en Ubuntu y en Windows. En macOS Intel se observó una carrera en la prueba de montaje cuando la comprobación terminaba antes de la espera. Se corrigió la prueba y se repitió 100 veces sin fallos en Linux. En el momento de integrar los cambios en main, los trabajos de macOS Intel y Apple Silicon de esa última revisión seguían en cola. Los resultados posteriores se pueden consultar en la ejecución enlazada al inicio.

La repetición de OCR obtuvo 14 aciertos en 14 casos. En un historial sintético de 25.685 tokens se recuperó la clave del primer mensaje. El modelo añadió una frase en vez de devolver exclusivamente el código. En el ensayo de un mensaje individual de más de 40.000 caracteres devolvió la palabra exacta. La restricción de letras no cubre todas las instrucciones de formato.

## Límites de la entrega actual

| Componente | Evidencia y motivo por el que falta validación |
| --- | --- |
| Linux | Probado en el ASUS y en rutas distintas. Falta un USB físico autorizado, expulsión y reconexión, pruebas prolongadas y cortes de alimentación. El audio requiere arecord y espeak-ng del anfitrión. No se detectó /dev/snd en el entorno de ejecución. Se probaron voz sintética y reconocimiento local, sin conversación acústica completa. |
| Windows y macOS | Se ensayó el código en Actions. En Windows, Qt offscreen produjo un PDF sin texto recuperable. La prueba pasó con Qt nativo, una fuente explícita y extracción adicional por PDFium. Faltan paquetes actuales con voz y OCR compatibles, apertura física, firma y notarización cuando proceda. Los ZIP históricos no validan esta revisión. |
| Auto Connect | El ZIP de ensayo de Linux ocupa 89.707.463 bytes. SHA-256 e20cdc64c9736d89c852d7ecbdf8a2e9d54c1e4c3988f0cc876240ffc46259aa. Se comprobó el arranque sin pantalla. Autorización de sesión, verificación, reconexión y revocación se probaron con dobles de prueba. La identidad de montaje no autentica físicamente el dispositivo. Sin instalación persistente ni validación de agentes de otros sistemas. |
| Entrenamiento y visión | Faltan CUDA BF16, pesos originales Transformers y conjuntos autorizados de calidad para LoRA. El módulo visual admite entrada local para MTMD. Faltan modelo visual y proyector compatibles para verificarlo. Se validó la preparación de la imagen. No se descargaron pesos nuevos. |
| Arranque y universal | Sin live-build, QEMU ni /dev/kvm locales. No se construyó ni probó una ISO BIOS/UEFI. No hay imagen de sistema o matriz completa de paquetes validados para distribuir una edición universal. |
| Actualización | Importación asistida y copias verificadas. No se verificaron actualizaciones automáticas firmadas, recuperación ante desconexiones físicas ni varios años de uso. |

## Espacio y limpieza

Las entregas acumuladas ocupan unos 17,49 GB. La carpeta work/DARAS-DESARROLLO representa aproximadamente **21,55 GB recuperables**, contando enlaces físicos compartidos una sola vez. Incluye los pesos de comparación de 3B, ausentes del paquete. Las cifras varían con las compilaciones.

El ZIP público está verificado en Releases y el código está en main. El ZIP local y su extracción están fuera de la carpeta de desarrollo. Algunos archivos comparten almacenamiento mediante enlaces físicos. No constituyen una copia ante avería del disco. Cierra la aplicación, conserva los modelos opcionales que quieras reutilizar y respalda tu base, documentos y contraseña en otra unidad. Verifica una restauración antes de retirar manualmente la carpeta de desarrollo. No se han eliminado archivos personales.
