# Evaluación local

Los scripts usan únicamente pesos locales de Qwen, dos hilos, temperatura cero y una conversación nueva por consulta. La batería general incluye cinco casos por área. La columna match indica coincidencia con un patrón definido antes de ejecutar, no una valoración semántica. Por ejemplo, una respuesta equivalente que no contenga el término esperado puede recibir un falso negativo. Los casos de memoria evalúan el contexto inmediato. Para recuperación antigua se usa largo.py.

| Área | Coincidencias | Casos |
| --- | ---: | ---: |
| Conversación | 5 | 5 |
| Español | 4 | 5 |
| Programación | 3 | 5 |
| Razonamiento | 4 | 5 |
| Estudios | 3 | 5 |
| Memoria inmediata | 4 | 5 |
| Organización | 3 | 5 |

Ejecuta `python evaluacion/general.py` para regenerar general.jsonl. El archivo se sobrescribe. La prueba aritmética original se conserva en resultados.jsonl. La herramienta determinista posterior resolvió las mismas 200 entradas, incluyendo los seis casos que el modelo respondió mal. Esta repetición no es un conjunto de prueba independiente ni un cambio de pesos.
