# DARAS AI · Entrega Linux con laboratorio

15 de diciembre de 2026 · [Código del paquete](https://github.com/Dirix24/Daras-IA/commit/f643d2d9a9bebb1a58067fb5bc8c75765fa0b5e7) · [Pruebas y publicación](https://github.com/Dirix24/Daras-IA/actions/runs/49466021285)

## Descarga y primer uso

**[DARAS-Linux-Portable.zip](https://github.com/Dirix24/Daras-IA/releases/download/linux-laboratorio.2/DARAS-Linux-Portable.zip)** · [SHA-256 de GitHub](https://github.com/Dirix24/Daras-IA/releases/download/linux-laboratorio.2/SHA256SUMS.txt) · [Edición anterior](https://github.com/Dirix24/Daras-IA/releases/tag/linux-hibrido.1)

Linux x86-64 en evaluación. El ZIP de GitHub mide 1.483.559.456 bytes y tiene SHA-256 `5d1c4564d17af4ec53a8b4c3de642796260cf6da4e347146403a87f4a357c423`. La compilación local se retiró tras la verificación. Usa el manifiesto de GitHub para esta descarga.

Extrae la carpeta completa en una unidad con permisos de escritura y ejecución. Abre Daras con doble clic. Elige No para empezar de cero. Para migrar, cierra la copia anterior, guarda un respaldo y elige Sí para importar una base de confianza. Conserva la versión anterior hasta comprobar tus datos. La base nueva usa SQLite sin cifrado salvo que actives la protección.

## Resultado de la verificación

- 69 pruebas locales y 19 comprobaciones del ejecutable en la repetición completa. Doble clic en Thunar, memoria, tarea y consulta de agenda comprobados en ventanas nativas de ensayo. [Incidencias y alcance](TEST_REPORT.md).
- Qwen2.5 1.5B incluido. La prueba con el 3B opcional consumió más memoria y tardó más. Con dos modelos se verificaron cuatro cálculos mediante la herramienta local. Con un único modelo se comprobó la incorporación de un cálculo y su persistencia al reiniciar. [Mediciones](BENCHMARKS.md).
- El laboratorio trabaja por turnos. Las hipótesis permanecen separadas de la memoria. Solo se incorporan cálculos verificables a petición del usuario. Hay preparación experimental de entrenamiento fuera de la aplicación. No se entrenaron ni sustituyeron los pesos.
- En la consulta sobre las cinco leyes de Newton identificó tres, aunque la redacción tuvo imprecisiones y las dos referencias procedían de Wikimedia. No se pudo confirmar una noticia reciente de la prueba. El revisor puede repetir errores del modelo. La fiabilidad para estudiar sin contrastar sigue limitada.
- Para trabajar sin búsquedas elige Offline desde el globo. En Automático autoriza solo temas públicos concretos. Los ensayos y las notas se guardan por separado. [Guía de uso](docs/USO.md).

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
| Auto Connect | El ZIP de ensayo retirado de Linux ocupaba 89.707.463 bytes. SHA-256 e20cdc64c9736d89c852d7ecbdf8a2e9d54c1e4c3988f0cc876240ffc46259aa. Se comprobó el arranque sin pantalla. Autorización de sesión, verificación, reconexión y revocación se probaron con dobles de prueba. La identidad de montaje no autentica físicamente el dispositivo. Sin instalación persistente ni validación de agentes de otros sistemas. |
| Entrenamiento y visión | Faltan CUDA BF16, pesos originales Transformers y conjuntos autorizados de calidad para LoRA. El módulo visual admite entrada local para MTMD. Faltan modelo visual y proyector compatibles para verificarlo. Se validó la preparación de la imagen. No se descargaron pesos nuevos. |
| Arranque y universal | Sin live-build, QEMU ni /dev/kvm locales. No se construyó ni probó una ISO BIOS/UEFI. No hay imagen de sistema o matriz completa de paquetes validados para distribuir una edición universal. |
| Actualización | Importación asistida y copias verificadas. No se verificaron actualizaciones automáticas firmadas, recuperación ante desconexiones físicas ni varios años de uso. |

## Verificación independiente y limpieza

El 15 de diciembre de 2026 se retiró la carpeta de desarrollo de su ruta original. Se descargaron de nuevo el ZIP de linux-laboratorio.2 y su manifiesto desde GitHub Releases. El SHA-256 coincidió con el publicado. También se verificaron los archivos incluidos en pesos.sha256 y el permiso de ejecución.

La compilación local y el ejecutable descargado superaron por separado las 19 comprobaciones de autoprueba en Linux con Qt sin pantalla, directorios de usuario temporales y sin activar el entorno Python de desarrollo. Se usaron datos sintéticos. Estas comprobaciones incluyen inferencia local, recuperación de Biblioteca, OCR, carga de Vosk y persistencia. El ensayo no certifica el micrófono, una unidad USB física ni otros sistemas operativos.

| Espacio disponible en el mismo sistema de archivos | Bytes | GB decimales | GiB |
| --- | ---: | ---: | ---: |
| Antes de descargar y limpiar | 873.919.610.880 | 873,92 | 813,90 |
| Después de limpiar | 920.648.863.744 | 920,65 | 857,42 |
| Recuperación neta medida | 46.729.252.864 | 46,73 | 43,52 |

Se retiraron los entornos de desarrollo, las dependencias locales del proyecto, los modelos de prueba, las compilaciones, los paquetes redundantes y la descarga de comprobación. El espacio disponible puede variar por actividad del sistema. Se preservaron las bases originales y se aislaron los archivos de datos y copias de procedencia incierta con permisos privados. La comprobación de integridad de la base personal fue satisfactoria y su huella permaneció idéntica. Los datos privados quedaron fuera de GitHub.

Para volver a utilizar la aplicación, extrae el ZIP en una carpeta nueva e importa la base de confianza durante el primer inicio. Conserva el original hasta comprobar que puedes recuperar los datos.
