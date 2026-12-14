#!/bin/bash
set -euo pipefail
out="${1:?Indica un directorio de compilación nuevo}"
mkdir -p "$out"
python -m PyInstaller -w -D --name Daras --add-data ui:ui --collect-all llama_cpp --collect-binaries vosk --collect-binaries onnxruntime --collect-all pypdfium2_raw --collect-all pypdfium2 --collect-data pptx --collect-data docx --exclude-module playwright --exclude-module huggingface_hub --distpath "$out/dist" --workpath "$out/build" --specpath . noche.py
