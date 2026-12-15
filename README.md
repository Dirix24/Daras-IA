# DARAS AI · Escritorio

Asistente personal de Dirix24 para estudiar y organizar el trabajo con inferencia local. Aplicación de desarrollo en Qt 6 y PySide6. El modo de conversación se ejecuta en el equipo, sin navegador ni servicio web local.

## Linux x86-64 · laboratorio y chat híbrido

**[Descargar DARAS-Linux-Portable.zip · 1,48 GB](https://github.com/Dirix24/Daras-IA/releases/download/linux-laboratorio.2/DARAS-Linux-Portable.zip)** · [SHA-256](https://github.com/Dirix24/Daras-IA/releases/download/linux-laboratorio.2/SHA256SUMS.txt) · [Versión y requisitos](https://github.com/Dirix24/Daras-IA/releases/tag/linux-laboratorio.2)

Versión de evaluación para Linux x86-64. La construcción pública se comprobó en Ubuntu 24.04. El ZIP incluye Python, Qwen2.5 1.5B Q4_K_M, E5, Vosk y OCR en español. La voz en Linux utiliza arecord y espeak-ng del sistema.

1. Extrae toda la carpeta en una ubicación con permisos de escritura y ejecución. Abre **Daras** con doble clic.
2. En el primer inicio elige **No** para empezar de cero. Para conservar datos, cierra la copia anterior, [haz un respaldo](PORTABLE.md) y elige **Sí** para seleccionar tu base o copia cifrada. El cifrado de una base nueva viene desactivado.
3. En el chat pulsa el **globo**. En **Automático**, abre **Autorizar temas públicos** y escribe un tema por línea. Para comprobar un concepto como «leyes de Newton», autoriza esas palabras. Cuando se requiera verificación, el buscador recibe el tema autorizado. Las notas y documentos se procesan en el equipo.
4. Activa **Guardar y actualizar fuentes autorizadas** para reutilizar las referencias sin conexión. Puedes revisar y eliminar esas notas en Investigación. Usa **Offline** para impedir nuevas búsquedas o **Investigación** para ampliar la consulta. Para quitar los permisos elige **Revocar Internet y pausar búsquedas**.

## Laboratorio

![Ensayo real de cálculo en la ventana del laboratorio](docs/lab.png)

Escribe un objetivo y pulsa **Añadir a la cola**. Puedes elegir una especialidad o dejar la selección automática. Al volver al chat se mantienen los ensayos. La aplicación debe seguir abierta. Cuando envías un mensaje, el trabajo en segundo plano cede el turno y puede reiniciarse después.

**Cómo funciona.** La ventana Qt gestiona la cola en SQLite. Un hilo de baja prioridad pide una hipótesis al modelo, obtiene una solución alternativa, recoge una revisión y registra cada intercambio. Principal, Investigador, Razonador, Evaluador, Educador, Programador y Gestor son roles. El ZIP incluye un solo modelo conversacional que trabaja por turnos. El coordinador controla las herramientas. Los textos generados no pueden activar comandos. Cada ensayo dispone de tres generaciones breves y un límite de tiempo cooperativo de cuatro minutos. Las operaciones de carga y red pueden tardar en detenerse.

**Qué se puede guardar.** Las hipótesis quedan en el historial del laboratorio. Solo un cálculo que el motor local puede volver a comprobar se incorpora con **Guardar verificado** a Biblioteca. En la captura dos propuestas coincidieron en 13304. La calculadora corrigió 456 × 29 a 13224. Una coincidencia entre agentes no prueba un hecho.

**Memoria y agenda.** Prueba «Recuerda que estoy estudiando mecánica», «Organiza mi semana» y «¿Qué estudio?». El plan tiene en cuenta los compromisos de cada día y no cambia tu agenda. Puedes pedir «Mis recuerdos» o editarlos en Memoria. «Deshacer» revierte la última creación local disponible entre las veinte recientes sin editar. El historial se administra por separado. Las acciones sensibles, destructivas y de mayor impacto todavía requieren autorización. La detección de datos sensibles es heurística.

![Chat offline en el ejecutable Linux con datos de ensayo](docs/chat-lab.png)

**Modos.** Normal responde localmente en el chat. Automático usa permisos por tema. Profundo permite investigación ampliada y una revisión local de respuestas libres. Investigación permite una búsqueda puntual. Offline desactiva búsquedas de chat y de fondo. Para retirar permisos guardados usa Revocar. No incluyas información privada en temas públicos.

**Modelos y recursos.** Qwen2.5 1.5B permanece como base por latencia y memoria. El laboratorio puede usar una copia local del Qwen2.5 3B calibrado en modelos/laboratorio para investigar y revisar, con alimentación de red y RAM libre suficiente. Se identifica por SHA-256. El ZIP funciona sin ese archivo. La aplicación vigila carga, memoria, espacio y sensores disponibles. No hay un límite físico garantizado de RAM, ni ejecución neuronal paralela. En cuatro cálculos la salida inicial acertó dos y la verificada acertó cuatro. Consulta [mediciones y límites](BENCHMARKS.md) y [entrenamiento experimental separado](entrenamiento/README.md).


[Guía del chat](docs/USO.md#chat-híbrido-en-linux) · [Estado de implementación](IMPLEMENTATION_STATUS.md) · [Pruebas de distribución](https://github.com/Dirix24/Daras-IA/actions/runs/49466021285)

La selección de fuentes utiliza coincidencias temáticas, dominios, fechas disponibles y deduplicación. Qwen redacta la explicación con los textos recuperados y el programa añade las direcciones originales. Las referencias pueden compartir origen. La detección de incertidumbre es imperfecta. Revisa las fuentes cuando necesites precisión.

El panel diario reúne hábitos, objetivos y listas. Puedes buscar en el historial, fijar conversaciones, agruparlas por proyecto y elegir si otro chat puede aportar contexto. La biblioteca admite EPUB y documentos escaneados. Puedes exportar a PDF, DOCX, XLSX, PPTX, Markdown y texto.

![Panel diario con datos de ejemplo](docs/dia.png)

[Informe](FINAL_REPORT.md) · [Pruebas](TEST_REPORT.md) · [Evaluaciones](BENCHMARKS.md) · [Novedades](CHANGELOG.md) · [Próximos pasos](ROADMAP.md)

## Linux · Aula adaptativa

En **Estudios → Práctica adaptativa** puedes practicar cálculo, fracciones, programación, razonamiento y español. Las sesiones de 3 a 30 preguntas incluyen correcciones explicadas. La planificación reparte los repasos a partir de tus aciertos y errores. Para estudiar una materia propia, añade fichas o utiliza el chat y la biblioteca.

![Corrección real de una práctica de fracciones](docs/aula.png)

La nueva edición Linux incluye consolidación de memoria y documentos al cambiar de día, revisión de preferencias contradictorias e investigación periódica autorizada por tema. La comparación de extractos destaca dominios, cifras y palabras comunes. No determina automáticamente qué afirmaciones son ciertas.

[Informe de esta fase](FINAL_REPORT.md) · [Evaluación general](evaluacion/README.md) · [Datos de los 35 casos nuevos](evaluacion/general.jsonl)

El ejecutable de la raíz del repositorio pertenece al [prototipo histórico](docs/LEGACY.md). Usa el ZIP portable de la versión preliminar. El ZIP de código fuente y los artefactos de compilación de otras plataformas carecen de modelos.

## Funciones

- Chat con respuesta progresiva y carga del historial en páginas de 40 mensajes. Los extractos para el modelo no reemplazan el texto guardado.
- Memoria mediante «Recuerda que estoy estudiando mecánica», «recuerda:» y «corrige:». El chat temporal omite la memoria y la biblioteca. Los documentos se consultan localmente con selección textual y reordenación semántica E5 si están instalados sus pesos.
- Agenda y tareas en español. Los cambios recurrentes requieren confirmación. Prueba «Crea una tarea repasar química mañana a las 18:00 prioridad alta cada semana». Importación y exportación básica de ICS.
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

El aprendizaje actual recupera notas y fuentes. No entrena automáticamente el modelo. Auto Connect dispone de un agente de sesión experimental. El sistema booteable sigue pendiente. No se instala ningún agente en los equipos y no se modifican discos. Los pasos de configuración de voz y recuperación se detallan en la [guía](docs/USO.md).

## Compilar desde código

Usa un entorno virtual Python 3.13 con Tk para los conectores históricos. Ejecuta desde la raíz.

```sh
python -m pip install --prefer-binary --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r requirements-desktop.txt
python -m unittest discover -s tests -v
bash distribucion/compilar.sh build/linux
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


## Documentación técnica

[Arquitectura](ARCHITECTURE.md) · [Memoria](MEMORY.md) · [Aprendizaje](LEARNING.md) · [Entrenamiento](TRAINING.md) · [Privacidad](PRIVACY.md) · [Seguridad](SECURITY.md) · [Auto Connect](AUTO_CONNECT.md) · [USB arrancable](BOOTABLE.md) · [Licencias](THIRD_PARTY_LICENSES.md)

La construcción con modelos y OCR se detalla en el [flujo de distribución](.github/workflows/linux-preview.yml). El paso de compilación por sí solo genera la aplicación sin los recursos externos.
