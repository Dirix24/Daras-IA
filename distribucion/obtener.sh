#!/bin/bash
# Solo para máquinas de compilación nuevas. La aplicación no descarga pesos.
set -euo pipefail
mkdir -p modelos/ocr
fetch(){
  if [[ ! -s "$2" ]]; then
    curl -fsSL --retry 3 "$1" -o "$2.part"
    mv "$2.part" "$2"
  fi
}
fetch 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf' qwen.gguf
fetch 'https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/tokenizer.json' modelos/tokenizer.json
fetch 'https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/onnx/model_quantized.onnx' modelos/model_quantized.onnx
fetch 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/spa.traineddata' modelos/ocr/spa.traineddata
if [[ ! -d modelos/vosk-model-small-es-0.42 ]]; then
  fetch 'https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip' modelos/voz.zip
  echo '09b239888f633ef2f0b4e09736e3d9936acfd810bc65d53fad45261762c6511f  modelos/voz.zip' | sha256sum -c
  unzip -q modelos/voz.zip -d modelos
fi
sha256sum -c distribucion/pesos.sha256
