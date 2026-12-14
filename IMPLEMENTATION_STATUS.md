# Estado de implementación

Actualizado el 14 de diciembre de 2026. Rama inicial main en bb5e356. La edición de escritorio sigue en desarrollo.

| Área | Comprobado | Trabajo pendiente |
| --- | --- | --- |
| Escritorio | Ventana Qt en Linux con inferencia real y biblioteca local. 27 pruebas locales. | Validación de accesibilidad y flujos completos en otros sistemas. |
| Estudios | Fichas por materia, corrección literal y repaso con intervalos. Planificador diario de sesiones. | Evaluación razonada automática, diagnóstico de nivel y planes adaptativos. |
| Organización | Comandos en español, fechas, prioridad, repetición diaria o semanal, vista por rango e ICS básico. | Notificaciones físicas en cada sistema, edición avanzada de proyectos, mes natural y recurrencias ICS completas. |
| Investigación | Una consulta de prueba en segundo plano guardó 6325 caracteres en SQLite. Pausa y cancelación locales descartan resultados. | Lectura y contraste integral, caducidad, cuotas globales, más pruebas de red hostil y recuperación al desconectar. |
| Conversaciones | 161 turnos sintéticos, 25.685 tokens, recuperación correcta del primer código. Mensaje de más de 40.000 caracteres respondido. Paginación de 40 turnos. | Medición en historiales de años, resúmenes persistentes y búsqueda vectorial exhaustiva. |
| Aprendizaje | Memoria explícita y recuperación de documentos, E5 multilingüe y panel de incorporaciones. | Detección sistemática de contradicciones, consolidación diaria y actualización autónoma. |
| Entrenamiento | Se validó el filtro de autorización, duplicados y separación de datos en entrenamiento/adaptar.py. | No se ejecutó el entrenamiento ni la integración con GGUF. Requiere pesos Transformers separados y una estación CUDA BF16. |
| Voz | eSpeak NG produjo un WAV y Vosk reconoció el texto sintético en español. | Entrada y salida físicas, selección de voces, volumen y conversación continua. En Linux se requieren arecord y espeak-ng. |
| Privacidad | Migración SQLite, rechazo de contraseña errónea y de copia dañada, recuperación de respaldo, eliminación y apertura posterior. | Prueba prolongada de inactividad, cortes de corriente y bases grandes. El almacenamiento inicial está sin cifrar. |
| Plataformas | Linux x86-64 probado en escritorio. Compilaciones de Linux ARM64 y Windows x64 verificadas en CI. | Dispositivos físicos, pruebas completas en macOS y Windows ARM64, firma y notarización. |
| Auto Connect | Sin agentes instalados. | Registro de dispositivos, verificación de integridad, revocación y pruebas de montaje real. |
| Booteable | Sin cambios en discos físicos. | No hay imagen validada. Faltan herramientas live-build y QEMU en el entorno de trabajo y ensayos BIOS y UEFI. |
| Modelos | Qwen2.5 1.5B Q4_K_M. 194/200 respuestas de aritmética exactas. Panel CPU, memoria, batería y disco. | Comparación con modelos mayores, detección fiable de VRAM y selección automática. |
| Distribución | ZIP local de desarrollo Linux con pesos, tokenizador y modelo de voz. | Paquete universal sin duplicación, USB real y Releases estables. |

## Reproducción

- `python -m unittest discover -s tests -v` con las dependencias de escritorio.
- `python evaluacion/largo.py` para el historial largo y el mensaje extenso.
- `python evaluacion/medir.py resultados-locales.jsonl` para 200 entradas independientes sin historial. La batería mide solo operaciones numéricas, no exactitud general.
- [Compilación tras corregir el bloqueo de SQLite en Windows](https://github.com/Dirix24/Daras-IA/actions/runs/49362893496). [Reintento específico con MSVC ARM](https://github.com/Dirix24/Daras-IA/actions/runs/49362975391).

Los pesos viven fuera del historial Git. No hay publicación estable de estos cambios.
