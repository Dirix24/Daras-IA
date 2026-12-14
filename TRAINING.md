# Entrenamiento opcional

El entrenamiento [se ejecuta aparte](entrenamiento/README.md) con datos autorizados. El perfil de Qwen2.5 1.5B exporta matrices Q/V de rango 8 en cada época a adaptador.gguf. Conserva el checkpoint PEFT y el registro de pérdidas. No se ha ejecutado entrenamiento real en este equipo.

En el escritorio actualizado, copia un adaptador compatible y de confianza en modelos/lora. Desde Configuración elige Activar adaptador LoRA. Se registran las huellas SHA-256 del archivo y del Qwen base. La siguiente carga comprueba ambas. Al usar un adaptador se usa qwen.gguf, incluso en los chats temporales. Selecciona Desactivar LoRA para volver al modelo base o elegir otra versión. Los hashes detectan cambios posteriores, no acreditan el origen ni el rendimiento.

El [ensayo de integración](evaluacion/adaptador.py) exportó 112 matrices neutras, cargó el adaptador en llama.cpp y comparó una generación determinista antes, durante y después. Las tres coincidieron. Esto comprueba la ruta del formato y la reversión. No mide la calidad de un adaptador entrenado. Eliminar un chat no deshace datos incluidos en un entrenamiento externo.
