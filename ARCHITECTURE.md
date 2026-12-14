# Arquitectura de escritorio

La ventana PySide6 vive en el hilo de Qt. La inferencia y la investigación tienen trabajadores separados. El modelo GGUF se carga de forma diferida, con exclusión mutua, y emite fragmentos que la ventana añade a la respuesta. No se inicia un servidor web. El modelo y las herramientas de la edición actual no necesitan los pesos de Cerebro. Los conectores históricos se reutilizan desde companiona.py.

## Interfaces

- **nucleo.Core v1** coordina migraciones aditivas, permisos, historial, dos niveles de extractos, búsqueda y cálculos. Store mantiene la conexión SQLite y la frontera transaccional. La coordinación de voz, generación y cronómetro aún reside en los controladores Qt.
- **continuidad** reúne mensajes recientes, preferencias activas y pasajes de la biblioteca. Usa selección léxica y E5 para reordenar un máximo de 24 candidatos. No se incrusta toda la base en cada pregunta.
- **gestion, aula y conocimiento** almacenan tareas, repaso, ejercicios, cola y consolidaciones. **personal** controla las vistas de gestión y exportación. **documentos** transforma archivos y OCR en texto.
- **boveda** implementa el modo cifrado opcional mediante bibliotecas criptográficas. **recursos** estima la selección local. **autoprueba** usa una base temporal propia para comprobar el binario.

El programa no concede al modelo un intérprete de comandos. Las acciones de organización proceden del mensaje explícito en el chat ordinario. Las herramientas de programación usan lectura, análisis sintáctico y comparación estática.

Consulta [Memoria](MEMORY.md), [Seguridad](SECURITY.md) y [Portabilidad](PORTABLE.md).
