# DARAS AI · Escritorio

Asistente personal de Dirix24 para estudiar y organizar el trabajo con inferencia local. Aplicación de desarrollo en Qt 6 y PySide6. El modo de conversación se ejecuta en el equipo, sin navegador ni servicio web local.

![Ventana Linux de la aplicación](docs/escritorio.png)

[Guía de uso](docs/USO.md) · [Estado de implementación](IMPLEMENTATION_STATUS.md) · [Compilaciones](https://github.com/Dirix24/Daras-IA/actions) · [Versiones](https://github.com/Dirix24/Daras-IA/releases)

## Linux · Aula adaptativa

En **Estudios → Práctica adaptativa** puedes practicar cálculo, fracciones, programación, razonamiento y español. Las sesiones de 3 a 30 preguntas incluyen correcciones explicadas. La planificación reparte los repasos a partir de tus aciertos y errores. Para estudiar una materia propia, añade fichas o utiliza el chat y la biblioteca.

![Corrección real de una práctica de fracciones](docs/aula.png)

La nueva edición Linux incluye consolidación de memoria y documentos al cambiar de día, revisión de preferencias contradictorias e investigación periódica autorizada por tema. La comparación de extractos destaca dominios, cifras y palabras comunes. No determina automáticamente qué afirmaciones son ciertas.

[Informe de esta fase](FINAL_REPORT.md) · [Evaluación general](evaluacion/README.md) · [Datos de los 35 casos nuevos](evaluacion/general.jsonl)

## Abrir una distribución portable

1. Extrae la carpeta completa en una unidad con permisos de escritura y ejecución.
2. Mantén juntos el programa, la carpeta de dependencias, qwen.gguf y modelos. No mezcles archivos de distintos sistemas operativos.
3. En Linux haz doble clic en Daras. En Windows abre Daras.exe. En macOS abre Daras.app. Los artefactos de CI carecen de modelos y son solo para desarrollo.

No hay una versión estable verificada de esta edición. Los paquetes completos se publicarán cuando superen las pruebas de distribución y de hardware. El archivo Daras de la raíz del repositorio corresponde al [prototipo histórico](docs/LEGACY.md). El ZIP de GitHub con el código fuente no es el paquete portable.

## Funciones

- Chat con respuesta progresiva y carga del historial en páginas de 40 mensajes. Los extractos para el modelo no reemplazan el texto guardado.
- Memoria explícita mediante «recuerda:» y «corrige:». El chat temporal omite la memoria y la biblioteca. Los documentos se consultan localmente con selección textual y reordenación semántica E5 si están instalados sus pesos.
- Agenda y tareas mediante comandos en español con confirmación. Ejemplo: «Crea una tarea repasar química mañana a las 18:00 prioridad alta cada semana». Importación y exportación básica de ICS.
- Fichas por materia, corrección por coincidencia de texto, repaso espaciado, progreso y planificación de sesiones.
- Investigación inmediata o programada por tema. La cola persiste al reiniciar. La aplicación debe estar abierta para ejecutar consultas y avisar de recordatorios.
- En Linux, dictado Vosk en español y lectura mediante eSpeak NG cuando existen los programas locales arecord y espeak-ng.
- Cifrado opcional y copias protegidas en Configuración. El modo inicial usa SQLite sin cifrar.

## Componentes y requisitos

| Componente | Función |
| --- | --- |
| noche.py | Ventana, historial, generación local con llama.cpp y Qwen2.5 1.5B Instruct Q4_K_M |
| continuidad.py | Selección de pasajes, extractos y vectores multilingües con ONNX Runtime |
| gestion.py y escritorio.py | Calendario, comandos, exámenes, cola, voz y recordatorios |
| boveda.py | Base en memoria con instantáneas Fernet y clave derivada mediante scrypt |
| entrenamiento/ | [Experimento LoRA separado](entrenamiento/README.md), sin validación de entrenamiento |

El equipo de referencia tiene CPU de dos núcleos físicos, cuatro hilos y unos 9 GiB de RAM. El motor usa hasta cuatro hilos y una ventana de 4096 tokens. En el equipo de referencia emplea dos hilos con alimentación normal. La selección de pesos ChatML opcionales considera la RAM disponible y la batería. Una unidad con 4 GiB libres permite alojar la carpeta Linux y el ZIP, pero los documentos y las copias consumen espacio adicional. Un volumen montado sin permisos de ejecución no permite el arranque directo.

## Pruebas y rendimiento

Se comprobaron en Linux x86-64 la ventana, inferencia sin conexión, recuperación de datos, guardado de una consulta real y cifrado con recuperación. En una conversación sintética de 25.685 tokens el modelo recuperó el código del primer mensaje. La evaluación directa del modelo obtuvo 194 coincidencias estrictas en 200 consultas aritméticas en 184,705 segundos acumulados. Pico de memoria residente del proceso de prueba de 2.192.548 KiB. No mide razonamiento general, voz ni rendimiento en otras máquinas. [Resultados completos](evaluacion/resultados.jsonl).

Las compilaciones de Linux ARM64, Windows x64 y ARM64, macOS Intel y Apple Silicon se comprueban por separado en Actions. Faltan validación física, firma y notarización cuando corresponda. Ningún resultado de compilación sustituye esas pruebas.

La batería adicional de 35 consultas cortas obtuvo 26 coincidencias automáticas. Los cinco ejemplos de memoria prueban el contexto inmediato. Las coincidencias no son una medida general de inteligencia. El cálculo local añadido posteriormente resolvió las 200 operaciones de la primera batería con el mismo conjunto de entradas, sin alterar los resultados originales de Qwen.

La interfaz permite autorizar una conversación de hasta cinco intervenciones en Linux. Requiere Vosk español, arecord y eSpeak NG. Las voces de lectura incluyen castellano, español latinoamericano, inglés y francés. El micrófono y la salida física siguen pendientes de validación.

## Privacidad y límites

El cifrado se activa por decisión del usuario. La base descifrada reside en memoria. Una copia anterior puede volver a introducir registros eliminados solo si se restaura manualmente. El sobrescrito no garantiza borrado físico en flash. No envíes documentos o información personal a buscadores. Las fuentes recuperadas pueden contener errores o instrucciones engañosas. El acceso a las herramientas de organización se limita a mensajes escritos directamente y confirmados.

El aprendizaje actual recupera notas y fuentes. No entrena automáticamente el modelo. Auto Connect y el sistema booteable siguen pendientes. No se instala ningún agente en los equipos y no se modifican discos. Los pasos de configuración de voz y recuperación se detallan en la [guía](docs/USO.md).

## Compilar desde código

Usa un entorno virtual Python 3.13 con Tk para los conectores históricos. Ejecuta desde la raíz.

```sh
python -m pip install --prefer-binary --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r requirements-desktop.txt
python -m unittest discover -s tests -v
python -m PyInstaller -y -w -D --name Daras --add-data ui:ui --collect-all llama_cpp --collect-binaries onnxruntime --collect-binaries vosk noche.py
```

Coloca los siguientes archivos junto al programa o junto a Daras.app. No se descargan automáticamente al abrir.

| Recurso | Ubicación |
| --- | --- |
| [Qwen Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | qwen.gguf |
| [Conversión E5 ONNX](https://huggingface.co/Xenova/multilingual-e5-small) | modelos/model_quantized.onnx y modelos/tokenizer.json |
| [Vosk español pequeño 0.42](https://alphacephei.com/vosk/models) | modelos/vosk-model-small-es-0.42/ |

SHA-256 de Qwen: `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`. Para reproducir las evaluaciones con los pesos en la raíz, ejecuta `python evaluacion/medir.py resultados-locales.jsonl` y `python evaluacion/largo.py`.

## Créditos

Código MIT. Qt y PySide6 dinámicos bajo LGPLv3. Lucide incluye licencia en ui. Qwen y el modelo Vosk español pequeño usan Apache 2.0. [Multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small) se publica con licencia MIT. Revisa las condiciones de cada dependencia antes de redistribuir un binario.
