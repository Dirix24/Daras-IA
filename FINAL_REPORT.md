# DARAS AI · Informe de Linux Aula

14 de diciembre de 2026. Esta edición continúa sobre [main f6ef874](https://github.com/Dirix24/Daras-IA/commit/f6ef87461a3a8dc25ec34cd0ed100abff5fab789) y conserva la arquitectura de escritorio Qt 6 y el motor Qwen. No se ha certificado como distribución estable.

## Entrega

El paquete local DARAS-Linux-Aula.zip contiene el ejecutable, el runtime, la interfaz, Qwen2.5 1.5B Q4_K_M, E5 multilingüe cuantizado, el tokenizador, Vosk español pequeño, licencias y manual. Tamaño de 1.434.424.282 bytes. SHA-256:

```
a5323d75d830f4fa3a52975c1b34ff9ebb13548cedb5c66f3ba27c3c21965d44
```

[Guía de uso](docs/USO.md) · [Estado por componente](IMPLEMENTATION_STATUS.md) · [Captura del aula](docs/aula.png) · [Pruebas de GitHub](https://github.com/Dirix24/Daras-IA/actions) · [Página de versiones](https://github.com/Dirix24/Daras-IA/releases)

No se ha publicado una descarga estable en GitHub Releases. El paquete local es una entrega de desarrollo para Linux x86-64. Los archivos de código fuente y los artefactos de CI sin modelos no son la distribución completa. Los controles de voz dependen de arecord y espeak-ng del sistema.

## Pruebas y alcance

- **Escritorio Linux.** En el ASUS X550LC se verificó la ventana nativa, el cálculo de 27 por 2 en el binario y la apertura y cierre de la práctica adaptativa. La edición previa también había superado la ejecución por doble clic en Thunar. Se extrajo el nuevo ZIP en otra ruta con espacios, se comprobó el bit de ejecución y se validaron las huellas de Qwen, E5 y el tokenizador. Una prueba de arranque sin pantalla creó la base allí y finalizó por tiempo de prueba a los cinco segundos. No se ha validado una unidad USB física.
- **36 pruebas locales.** Incluyen los casos de etapas previas, el flujo Qt del aula, niveles, calendario, aritmética exacta, fracciones, consolidación, borrado del índice, contraste y reglas para elegir el modelo. Los ensayos de RAM y batería usan umbrales y archivos sintéticos. No se ha cargado otro modelo grande.
- **Aula.** Sesiones de 3 a 30 preguntas en cinco materias con cuatro niveles. La prueba interactiva de cuatro ejercicios terminó con tres respuestas correctas y una incorrecta. Se verificaron 400 instancias de ejercicios mediante comprobaciones de consistencia. No equivalen a 400 consultas independientes al modelo ni acreditan la idoneidad pedagógica del contenido.
- **Evaluación neuronal.** Se mantienen los [200 casos numéricos](evaluacion/resultados.jsonl) de Qwen con 194 coincidencias en 184,705 segundos. El pico de memoria del proceso de evaluación fue de 2.192.548 KiB. La herramienta posterior de cálculo exacto acertó las 200 expresiones de esa misma batería. Es una nueva ejecución de las mismas preguntas. No implica mejora de los pesos.
- **35 casos nuevos.** [Resultados](evaluacion/general.jsonl) y [metodología](evaluacion/README.md). Coincidieron con el patrón 26 respuestas. Conversación 5/5, español 4/5, programación 3/5, razonamiento 4/5, estudios 3/5, memoria inmediata 4/5 y organización 3/5. Cada patrón aporta una comprobación estrecha de texto. En la fase anterior se recuperó un dato inicial de una conversación sintética de 25.685 tokens y otro de un mensaje individual de más de 40.000 caracteres.
- **Aprendizaje.** La consolidación al inicio del día de uso agrupa duplicados, extrae pasajes y detecta posibles conflictos entre preferencias de formato sencillo. Se comprobó el cambio de día con fechas controladas. El índice deriva de notas autorizadas, se invalida al editarlas y se elimina junto a ellas. Los informes pueden guardar recuentos históricos. No se han entrenado pesos.
- **Investigación.** Una búsqueda real sobre el sistema solar reunió seis extractos de tres dominios y programó la siguiente ejecución en siete días en una base de ensayo. Se recuperaron pasajes locales y se comprobó el informe. La cola también se probó con la red bloqueada, pausa, reinicio, reanudación, error y retirada del trabajo. Los ejemplos de URL inaceptable son datos de prueba. Las comparaciones destacan cifras y términos comunes, sin decidir la veracidad ni la independencia editorial.
- **Seguridad.** La batería incluye migración cifrada, contraseña incorrecta, recuperación explícita, rechazo de respaldo truncado, eliminación y reapertura. El cifrado es opcional, con scrypt y Fernet. No garantiza borrado físico en flash. No se ha ensayado una desconexión durante una escritura ni un uso prolongado de la base cifrada.
- **Voz y entrenamiento.** Vosk reconoció una frase española sintetizada con eSpeak NG. No se certifican micrófono real, conversación completa ni salida física. La preparación de datos de [LoRA experimental](entrenamiento/README.md) pasó pruebas de selección, filtrado y separación. El perfil requiere una GPU CUDA BF16 con 8 GiB de VRAM libre y pesos originales Transformers. No se dispone de esa configuración validada en este equipo. No se ejecutó entrenamiento, comparación de adaptadores ni activación en GGUF.

## Plataformas y bloqueos

| Sistema | Evidencia |
| --- | --- |
| Linux x86-64 | Edición Aula ejecutada localmente. Pendientes USB externo, audio físico y otros equipos. |
| Linux ARM64 | Pruebas y compilación de la fase anterior en Actions. Sin ejecución en dispositivo físico. |
| Windows x64 | Pruebas y compilación tras corregir el reemplazo de SQLite abierta. Sin validar en un escritorio físico ni firmar. |
| Windows ARM64 | Compilación y pruebas de la fase anterior tras activar GGML_NATIVE en MSVC. Sin validar físicamente. |
| macOS Intel y Apple Silicon | Compilación y pruebas de la fase anterior. Sin notarización ni validación física. |

[Resultados de la matriz anterior](https://github.com/Dirix24/Daras-IA/actions/runs/49362893496) · [Reintento de Windows ARM64](https://github.com/Dirix24/Daras-IA/actions/runs/49362975391)

No se instaló Auto Connect ni se generó una ISO. Quedan pendientes el agente autorizado, revocación y validación de dispositivos, la integración del sistema operativo y los ensayos BIOS y UEFI. El equipo expone /dev/kvm, pero no se encontraron live-build ni qemu-system-x86_64 instalados. No se formateó ni modificó ningún disco. También faltan la distribución universal, las pruebas físicas de las demás plataformas y la validación completa de los controles de voz. No se declara cumplida la especificación maestra.

## Archivos y conservación

Desarrollo en work/DARAS-DESARROLLO. El código mantiene la historia de Git. Los modelos y archivos privados quedan fuera de Git. En outputs se añadieron Daras-Aula, DARAS-Linux-Aula.zip, SHA256-Aula.txt, Aula.png, Guia-Aula.md y Evaluacion-general.jsonl. Se actualizaron IMPLEMENTATION_STATUS.md y FINAL_REPORT.md. Se conservaron las entregas previas. No se instalaron dependencias globales de desarrollo. Los registros de escritorio que gestione el sistema no se han inventariado.

Medición aproximada de 14,7 GiB contando los enlaces físicos solo una vez, con 8,2 GiB de entregas y otros 6,5 GiB exclusivos de la carpeta de desarrollo. Los enlaces físicos en un mismo disco no protegen ante averías. Copia el paquete y tus bases a otro dispositivo y comprueba la huella antes de limpiar. Cierra la aplicación antes de expulsar el dispositivo. Si decides prescindir de los entornos y registros de prueba, la carpeta de trabajo que debes seleccionar es únicamente work/DARAS-DESARROLLO. No se ha borrado automáticamente. Los pesos y el ZIP completo de esta etapa no están respaldados por el repositorio de código.
