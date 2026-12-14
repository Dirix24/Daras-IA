# Informe de entrega · Linux Core

14 de diciembre de 2026 · [Código probado](https://github.com/Dirix24/Daras-IA/commit/2c8b270d666089a06582bcc6f0057ca1553b58d8) · [Pruebas de distribución](https://github.com/Dirix24/Daras-IA/actions/runs/49379034812)

## Entrega preliminar

[Descargar Linux x86-64](https://github.com/Dirix24/Daras-IA/releases/download/linux-core-preview.1/DARAS-Linux-Portable.zip) · [SHA-256 de GitHub](https://github.com/Dirix24/Daras-IA/releases/download/linux-core-preview.1/SHA256SUMS.txt) · [Guía de migración](PORTABLE.md)

Extrae la carpeta completa en una ubicación con escritura y ejecución. Abre Daras con doble clic. Qwen, E5, OCR español y Vosk se incluyen en el paquete. No se requiere un navegador, servidor web o instalación de Python. La aplicación guarda la base al lado del ejecutable. El cifrado se activa en Configuración. Conserva una copia de tu base antes de actualizar.

- GitHub Actions en Ubuntu 24.04 generó un ZIP de 1.483.500.400 bytes. Tras publicarlo, el flujo descargó el ZIP y verificó su SHA-256, `37195638daa40ca0813741869ea24aa2a3c8f0bb5b3c77ea74e29e918c3e110d`. Se comprobó el ejecutable extraído en una ruta distinta de la compilación, incluidos los pesos y una inferencia real. La verificación de la descarga compara el SHA-256 con el ZIP probado.
- La compilación local para el ASUS X550LC ocupa 1.466.688.733 bytes comprimida y unos 1,74 GB extraída. Su SHA-256 es `947be9d4b11371e564735bbc8862e97248f924add1280b0b9b7439e4b2f888a7`. Usa el fichero de verificación del mismo canal que la descarga. Las dos compilaciones son independientes.
- La apertura con doble clic se verificó en Thunar con una copia local aislada. El paquete de GitHub se ensayó en modo gráfico sin pantalla. Queda pendiente comprobar ese binario concreto en MX Linux y en un USB físico.

## Resultados y problemas detectados

Se conservaron el motor conversacional y el aula adaptativa. Se añadieron búsqueda incremental, resúmenes persistentes, permisos entre chats, panel diario, exportación de documentos, lectura de escaneos y análisis estático de código. [Estado por función](IMPLEMENTATION_STATUS.md) · [Cambios](CHANGELOG.md)

- 45 pruebas locales y 12 comprobaciones internas del ejecutable. El ensayo de 5.000 mensajes validó recuperación, cifrado, eliminación y reapertura. Un fallo de escritura podía dejar cambios en memoria. Ahora se recupera el último estado guardado y se comprueba mediante un fallo simulado.
- La herramienta de cálculo resolvió las 200 entradas aritméticas previas. En las 196 preguntas nuevas el modelo incumplió con frecuencia el formato de respuesta. Una respuesta fue exacta y 146 comenzaron por la opción correcta. El OCR acertó los 14 casos impresos sintéticos. [Evaluaciones](BENCHMARKS.md) · [Pruebas](TEST_REPORT.md)
- La consolidación organiza información autorizada. El contraste compara extractos y cifras. No acredita la veracidad de las fuentes. El asistente no modifica sus pesos. Faltan una estación CUDA BF16 y pesos de entrenamiento para validar LoRA. El audio físico requiere pruebas con micrófono, altavoces y utilidades del sistema.

## Plataformas y bloqueos

Solo se distribuye esta edición para Linux x86-64. Las compilaciones previas de Linux ARM64, Windows x64 y ARM64, macOS Intel y Apple Silicon no verifican esta versión. Faltan pruebas físicas, firmas y distribución universal. Auto Connect carece de agentes verificados. No se creó una imagen de arranque. Faltan live-build, QEMU y ensayos de BIOS y UEFI. [Matriz de compatibilidad](COMPATIBILITY.md) · [Pendientes](ROADMAP.md)

## Almacenamiento y limpieza manual

En el equipo de desarrollo, las entregas acumuladas ocupan unos 10,66 GB en outputs. La carpeta temporal work/DARAS-DESARROLLO representa otros 10,86 GB potencialmente recuperables, contando una sola vez los archivos compartidos mediante enlaces físicos. Son medidas aproximadas que pueden cambiar al ejecutar la aplicación.

Fuera de la carpeta temporal se conservan las entregas locales, incluidos ejecutables, archivos ZIP, informes, capturas y resultados bajo outputs. También existen el repositorio y los artefactos remotos en GitHub. El escritorio y el sistema pueden registrar archivos recientes, cachés y temporales. No se ha realizado una auditoría global del equipo.

Cierra la aplicación. Conserva la carpeta portable completa, los documentos originales, la base y una copia protegida en otro dispositivo. Verifica una restauración en una carpeta nueva. Comprueba que no tengas cambios locales o perfiles que quieras conservar antes de retirar manualmente la carpeta temporal. Los enlaces físicos en un mismo disco no protegen de la pérdida de ese disco. No se han eliminado archivos personales.
