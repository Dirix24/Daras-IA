# Portabilidad y migración

Extrae el ZIP en una carpeta nueva con permiso de escritura y ejecución. El arranque Linux usa Daras, _internal, modelos y qwen.gguf. Conserva la carpeta completa. La distribución local no necesita que instales Python ni Ollama. El sistema aporta las bibliotecas de escritorio. Los controles de voz utilizan arecord y espeak-ng si existen.

1. Comprueba SHA256SUMS.txt del mismo canal que la descarga. Dos compilaciones independientes pueden producir ZIP distintos. En Linux se puede usar `sha256sum -c SHA256SUMS.txt` desde la carpeta que contiene ambos archivos.
2. Cierra la edición anterior. Haz una copia independiente de espacio.sqlite3 y de cualquier documento original. Si activaste el cifrado, guarda una copia protegida desde Seguridad y conserva la contraseña.
3. Copia la base a la nueva carpeta solo si el destino no contiene una base que quieras mantener. No copies el archivo de bloqueo. Abre Daras con doble clic y comprueba historial, preferencias y notas.
4. Si necesitas volver, cierra la aplicación y recupera la carpeta anterior con el respaldo previo a la migración. No mezcles dos bases. Nunca desconectes la unidad durante una escritura.

La aplicación utiliza rutas relativas al ejecutable. El sistema anfitrión puede gestionar accesos recientes, portapapeles, temporales de bibliotecas, registros de audio, archivos de paginación y cachés gráficas. Una copia temporal puede ocupar espacio junto a la base durante un guardado. La prueba en una ruta distinta con espacios no acredita un USB físico.

Los modelos opcionales van en modelos/chatml y deben ser compatibles y fiables. Para cambiar un modelo, utiliza una carpeta de prueba, comprueba los hashes originales y conserva la versión previa. La actualización de binarios es manual. No hay un actualizador automático firmado.

## Importación asistida en el código actualizado

El ZIP anterior linux-core-preview.1 no contiene este diálogo. En una carpeta nueva, al primer inicio elige Sí para importar una base de escritorio .sqlite3 o una copia protegida .vault propia. Cierra la aplicación antigua antes de hacerlo. El asistente comprueba la estructura y la integridad y solicita la contraseña cuando corresponde. Conserva el cifrado y rechaza un destino existente. Para empezar sin historial elige No. Los documentos externos y modelos adicionales se conservan aparte. No abras bases de procedencia desconocida.
