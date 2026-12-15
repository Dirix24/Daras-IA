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

La pérdida sobre el conjunto reservado se registra para la base y cada época. No demuestra una mejora general. Cada época exporta también un adaptador GGUF. La selección y reversión en Configuración son manuales. Conserva todas las versiones por separado y protege los archivos de entrenamiento.

## Opciones experimentales separadas del ejecutable

Con el entorno CUDA anterior y bitsandbytes, añadir `--entrenar --qlora` solicita NF4 con cálculo BF16. Se conserva el adaptador PEFT, sin exportarlo como GGUF. En LoRA convencional, `--entrenar --fusion-experimental` permite fusionar únicamente el adaptador recién entrenado sobre su propia base en memoria si la pérdida final baja en el conjunto reservado. La copia se escribe por separado. Estas rutas GPU quedan pendientes de ejecución con hardware compatible. Una reducción de pérdida no autoriza el despliegue. Antes de usar cualquier candidato hay que contrastarlo con preguntas independientes y comprobar regresiones, privacidad y rendimiento.

`python destilar.py ensayos.jsonl candidatos.jsonl` filtra registros con el formato de evaluacion/equipo.py que tengan autorización explícita por fila. Conserva solo respuestas de un modelo que coincidan con el cálculo local verificado. La salida requiere una nueva revisión y autorización. No uses las pruebas de calibración ni evaluación para entrenar. Esta preparación de datos no modifica pesos.
