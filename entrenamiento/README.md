# Adaptadores LoRA experimentales

Este módulo se ejecuta por separado en una estación de entrenamiento autorizada. No se incluye en la ventana Qt ni se activa automáticamente. Se probó únicamente la preparación de conjuntos. Los pesos base GGUF de la aplicación no se usan como modelo de entrenamiento.

Prepara un entorno aislado con PyTorch CUDA, Transformers y PEFT. Se necesitan pesos originales locales de Qwen en formato Transformers con safetensors y tokenizador. El perfil comprueba CUDA, BF16, 8 GiB de VRAM libre y 1 GiB de espacio. No se ha certificado que ese mínimo baste para todas las entradas.

Crea dos archivos JSONL disjuntos, fuera del repositorio. Revisa y anonimiza cada fila. El filtro heurístico de correos, dígitos y credenciales no garantiza anonimización. Ejemplo de formato con autorización desactivada:

```json
{"pregunta":"¿Cómo prefiero organizar el estudio?","respuesta":"Por temas, en bloques cortos.","autorizado":false}
```

Solo se aceptan filas con autorizado igual a true. Se requieren ocho filas de entrenamiento y tres de evaluación como mínimo. Ejecuta primero la validación.

```sh
python adaptar.py MODELO datos.jsonl evaluacion.jsonl SALIDA
```

Para ejecutar el entrenamiento añade --entrenar. La carpeta de salida debe ser nueva, su directorio padre debe existir y estar en el dispositivo donde quieras guardar los adaptadores. Cada época crea una versión separada. Pulsa Ctrl+C o crea un archivo DETENER dentro de SALIDA para interrumpir al final de un paso. Los checkpoints guardan adaptadores y no el estado del optimizador.

La pérdida sobre el conjunto reservado se registra para la base y cada época. No demuestra una mejora general. Sin integración de adaptadores en el motor GGUF no hay activación ni reversión automática en la aplicación. Conserva todas las versiones por separado y protege los archivos de entrenamiento.
