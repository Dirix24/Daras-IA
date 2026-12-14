# Componentes y licencias

El código propio se distribuye bajo [MIT](https://github.com/Dirix24/Daras-IA/blob/main/LICENSE). Los componentes de terceros conservan sus licencias. La distribución incluye los avisos localizados en los paquetes de construcción y la carpeta Licencias. Las bibliotecas de Qt son dinámicas y se mantienen separadas del ejecutable. El usuario puede reemplazarlas por versiones compatibles conforme a su licencia.

| Componente | Referencia |
| --- | --- |
| [Qt y PySide6 Essentials](https://www.qt.io/licensing/open-source-lgpl-obligations) | LGPLv3. [Fuentes de Qt](https://download.qt.io/archive/qt/6.9/6.9.3/) y [Qt for Python](https://download.qt.io/official_releases/QtForPython/) |
| [Qwen2.5 1.5B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | Apache 2.0, cuantización Q4_K_M sin modificar |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) y [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) | MIT |
| [Multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small) | MIT. [Conversión ONNX de Xenova](https://huggingface.co/Xenova/multilingual-e5-small) |
| [Vosk español pequeño 0.42](https://alphacephei.com/vosk/models) | Apache 2.0 |
| [Tesseract y datos de español](https://github.com/tesseract-ocr/tessdata_fast) | Apache 2.0. Motor enlazado por tesserocr |
| [Lucide](https://lucide.dev/license) | ISC y avisos de Feather en ui/LICENSE-lucide |
| [PyInstaller](https://pyinstaller.org/en/stable/license.html) | Excepción de distribución para su cargador |

Las herramientas de sonido arecord y eSpeak NG se usan cuando ya están instaladas en Linux. No se incluyen sus ejecutables. Las huellas de los pesos se conservan en pesos.sha256. El ejecutable anterior de la raíz, los ejemplos de evaluación y los datos personales no forman parte del paquete de escritorio.
