# Entrenamiento opcional

La edición de escritorio carga pesos GGUF para inferencia. No los modifica ni convierte tus conversaciones en entrenamiento. El módulo separado [entrenamiento/adaptar.py](entrenamiento/README.md) utiliza pesos originales Transformers y conjuntos JSONL explícitamente autorizados. Elige un ordenador compatible y revisa y anonimiza los ejemplos antes de trasladarlos.

Se han probado el consentimiento, la detección de duplicados y la separación de ejemplos. No se ha ejecutado un ciclo LoRA completo, ni medido pérdida, sobreajuste, regresiones o compatibilidad de adaptadores en llama.cpp. No se activan adaptadores automáticamente. Eliminar un chat no deshace datos incorporados previamente a un adaptador externo.
