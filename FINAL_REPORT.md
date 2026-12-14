# DARAS AI · Informe consolidado de entrega

14 de diciembre de 2026 · [Código de la revisión](https://github.com/Dirix24/Daras-IA/commit/4473c773a64b23569597696f3dd5802c632c50d8) · [Pruebas por plataforma](https://github.com/Dirix24/Daras-IA/actions/runs/49383891250)

**El escritorio Linux x86-64 se puede utilizar localmente. La especificación completa de DARAS 1.0 sigue sin cumplirse.** No se ha asignado una etiqueta estable ni publicado otra versión preliminar.

## Qué abrir

La entrega local actual está en outputs/Cierre-Linux. Haz doble clic en Daras/Daras. Para llevarla a otro equipo, extrae DARAS-Linux-Portable.zip en una carpeta nueva con permisos de escritura y ejecución. El ZIP mide 1.466.698.093 bytes y la carpeta extraída ocupa unos 1,89 GB. Su SHA-256 es `28d4b9285919cf879aa66e8f7eac1deafac05a4de0a64ef3c073ef6789069a8f`. Se verificaron la copia de entrega, los hashes de sus modelos y el arranque fuera del directorio de desarrollo.

Al abrir por primera vez, elige **No** para empezar de cero. Para conservar datos, cierra la aplicación antigua, guarda una copia independiente y elige **Sí** para seleccionar tu espacio.sqlite3 o un respaldo .vault de confianza. La aplicación conserva el cifrado anterior y rechaza el reemplazo de una base existente. Una base nueva queda inicialmente sin cifrar. Puedes activar la protección desde Configuración → Seguridad y copias. Guarda la contraseña por separado.

**Descarga pública anterior** · [ZIP Linux Core](https://github.com/Dirix24/Daras-IA/releases/download/linux-core-preview.1/DARAS-Linux-Portable.zip) · [SHA-256 correspondiente](https://github.com/Dirix24/Daras-IA/releases/download/linux-core-preview.1/SHA256SUMS.txt). Ese paquete de 1.483.500.400 bytes se descargó y comprobó en la [ejecución de distribución anterior](https://github.com/Dirix24/Daras-IA/actions/runs/49379034812). Carece de los cambios posteriores, incluido el asistente de importación.

## Qué funciona y qué se midió

- Aplicación Qt independiente, conversación Qwen offline, historial con búsqueda, permisos por conversación, E5, documentos, OCR español, agenda, tareas, proyectos y práctica adaptativa. Se conservó la interfaz y el motor. La selección de archivos ChatML utiliza RAM y batería. Solo se ensayó inferencia conversacional real con Qwen2.5 1.5B Q4_K_M.
- El programa revisa notas pendientes cada 15 minutos mientras está abierto. Puede comparar números con las mismas unidades por dominio y mantener la periodicidad de investigaciones autorizadas después de un error. Se comparan extractos. No hay verificación autónoma de hechos ni evaluación educativa abierta general.
- 55 pruebas locales. En el ejecutable extraído pasaron 13 comprobaciones de interfaz, práctica, documentos, reconocimiento óptico, carga de Vosk, inferencia con una nota, E5, formato y persistencia. El doble clic automatizado en Thunar mostró el primer inicio y la ventana del ejecutable correcto y creó la base en la carpeta de ensayo.
- Se importaron dos bases de la revisión anterior, con 5.000 mensajes cada una, una cifrada y otra en claro. Historial, preferencias y recuerdo de prueba se conservaron. Los originales quedaron idénticos byte a byte. En el ensayo separado de búsqueda y eliminación se generaron 167 bloques y no quedaron registros de la conversación al reabrir tras el borrado.
- Qwen obtuvo originalmente 194/200 en aritmética. La calculadora local resolvió las 200. En las 196 preguntas repetidas con generación restringida, 196 respetaron el formato y 156 fueron correctas, frente a una respuesta exacta y 146 letras iniciales correctas en el ensayo original. Se modificó la decodificación, sin reentrenar. El OCR previo acertó 14/14 textos sintéticos. Estos resultados no miden inteligencia general.
- Se comprobó exportación y carga de 112 matrices LoRA neutras en llama.cpp. Una generación determinista coincidió antes, durante y después. El ensayo acredita la reversión. No acredita mejora por entrenamiento ni conversión de un checkpoint entrenado.

## Verificación de cierre

Las 55 pruebas pasaron en el ASUS, en Ubuntu y en Windows. En macOS Intel se observó una carrera en la prueba de montaje cuando la comprobación terminaba antes de la espera. Se corrigió la prueba y se repitió 100 veces sin fallos en Linux. En el momento de integrar los cambios en main, los trabajos de macOS Intel y Apple Silicon de esa última revisión seguían en cola. Los resultados posteriores se pueden consultar en la ejecución enlazada al inicio.

La repetición de OCR obtuvo 14 aciertos en 14 casos. En un historial sintético de 25.685 tokens se recuperó la clave del primer mensaje. El modelo añadió una frase en vez de devolver exclusivamente el código. En el ensayo de un mensaje individual de más de 40.000 caracteres devolvió la palabra exacta. La restricción de letras no cubre todas las instrucciones de formato.

## Límites concretos de publicación

| Componente | Evidencia y motivo por el que falta validación |
| --- | --- |
| Linux | Probado en el ASUS y en rutas distintas. Falta un USB físico autorizado, expulsión y reconexión, pruebas prolongadas y cortes de alimentación. El audio requiere arecord y espeak-ng del anfitrión. No se detectó /dev/snd en el entorno de ejecución. Se probaron voz sintética y reconocimiento local, sin conversación acústica completa. |
| Windows y macOS | Se ensayó el código en Actions. En Windows, Qt offscreen produjo un PDF sin texto recuperable. La prueba pasó con Qt nativo, una fuente explícita y extracción adicional por PDFium. Faltan paquetes actuales con voz y OCR compatibles, apertura física, firma y notarización cuando proceda. Los ZIP históricos no validan esta revisión. |
| Auto Connect | El ZIP de ensayo de Linux ocupa 89.707.463 bytes. SHA-256 e20cdc64c9736d89c852d7ecbdf8a2e9d54c1e4c3988f0cc876240ffc46259aa. Se comprobó el arranque sin pantalla. Autorización de sesión, verificación, reconexión y revocación se probaron con dobles de prueba. La identidad de montaje no autentica físicamente el dispositivo. Sin instalación persistente ni validación de agentes de otros sistemas. |
| Entrenamiento y visión | Faltan CUDA BF16, pesos originales Transformers y conjuntos autorizados de calidad para LoRA. El módulo visual admite entrada local para MTMD. Faltan modelo visual y proyector compatibles para verificarlo. Se validó la preparación de la imagen. No se descargaron pesos nuevos. |
| Arranque y universal | Sin live-build, QEMU ni /dev/kvm locales. No se construyó ni probó una ISO BIOS/UEFI. No hay imagen de sistema o matriz completa de paquetes validados para distribuir una edición universal. |
| Actualización | Importación asistida y copias verificadas. No se verificaron actualizaciones automáticas firmadas, recuperación ante desconexiones físicas ni varios años de uso. |

## Espacio y limpieza

Las entregas acumuladas ocupan unos 14,14 GB. La carpeta work/DARAS-DESARROLLO representa aproximadamente **15,16 GB recuperables**, contando enlaces físicos compartidos una sola vez. Las cifras varían con las compilaciones y el uso.

Fuera de esa carpeta están las entregas bajo outputs, incluido un respaldo del agente de ensayo sin validar, los documentos, resultados y copias anteriores. También existen el código en GitHub y los artefactos de CI. No se instalaron servicios ni se modificaron discos de arranque. El sistema puede mantener cachés y registros recientes. No se auditó todo el equipo.

El código se publicó en main y se respaldó como Codigo-DARAS.zip en la carpeta de entrega. El ZIP de Linux y su extracción independiente están respaldados fuera del desarrollo en el mismo disco. Esto no protege contra avería física. Conserva los archivos originales, documentos externos y contraseña. Antes de retirar manualmente la carpeta temporal, guarda una copia en otra unidad, comprueba los hashes y restaura el historial en una carpeta nueva. Comprueba también que no tengas datos o trabajos locales sin copiar. No se han eliminado archivos personales.
