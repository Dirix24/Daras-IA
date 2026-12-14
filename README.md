# DARAS AI · Escritorio

Asistente personal de Dirix24 con ventana nativa de Qt 6, inferencia local y datos portables. Versión de desarrollo para Linux x86-64. Las pruebas de Windows y macOS están pendientes.

## Abrir en Linux

1. Extrae el paquete completo en una carpeta con permisos de escritura y ejecución.
2. Mantén juntos `Daras`, `_internal` y `qwen.gguf`.
3. Abre **Daras** con doble clic. Si el gestor pregunta, elige Ejecutar. No necesitas instalar Python ni un navegador.

El fichero Daras de la raíz del repositorio es el prototipo histórico. El paquete de escritorio se genera con noche.py. No uses el ZIP automático de código fuente como instalador.

## Uso

- Envía con Intro. Mayús + Intro añade una línea. Pulsa el cuadrado para detener. Ctrl + N abre otro chat, Ctrl + K busca en el historial y Ctrl + F busca en la conversación.
- El menú de tres puntos permite archivar, restaurar, borrar y abrir un chat temporal. Editar y regenerar añaden un turno nuevo conservando el anterior.
- El clip admite TXT, Markdown, código Python, CSV, JSON, PDF con texto y DOCX. El chat incluye los primeros 5000 caracteres. Para PDF se leen hasta 40 páginas. Si se agota el contexto, acorta el mensaje.
- Escribe una preferencia en Memoria y pulsa Guardar. El modelo puede recuperar recuerdos y fragmentos relacionados del historial, la Biblioteca y las investigaciones guardadas. El contexto es limitado y la recuperación usa coincidencias de palabras. No se reentrena el modelo.
- En Estudios escribe un tema y elige Usar en chat para preparar un plan. Proyectos conserva notas, Agenda organiza eventos por fecha y Tareas permite marcar el estado.
- Investigar solicita confirmación para enviar exclusivamente el texto de la consulta a buscadores externos. No envía adjuntos ni historial. Las solicitudes iniciadas pueden continuar al pulsar detener. Verifica los extractos con sus fuentes.
- Configuración cambia el tema y permite borrar todos los chats. Los recuerdos, notas y documentos se gestionan por separado.

## Datos y portabilidad

La base local espacio.sqlite3 se crea junto al programa. Está **sin cifrar**. Cierra la ventana antes de copiar o expulsar la unidad. Protege el dispositivo y guarda copias de seguridad. Un chat temporal omite la base de conversaciones y memoria. No garantiza borrado forense. Las bases antiguas se conservan aparte.

Linux requiere bibliotecas del sistema compatibles con la compilación, entorno gráfico y un volumen que permita ejecutar archivos. Prueba realizada en un ASUS X550LC con Debian 13 y pantalla de 1366 × 768. No se ha certificado otro ordenador ni un USB físico.

## Desarrollo

Se eligió PySide6 Essentials por sus controles nativos, accesibilidad desde Python y compatibilidad directa con el motor, sin WebView, servidor ni proceso de navegador. Slint requeriría otra integración gráfica y Tauri añadiría un runtime web.

Usa Python 3.13 con Tk disponible para los conectores históricos. Ejecuta desde la raíz en un entorno virtual.

```sh
python -m pip install --prefer-binary --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r requirements-desktop.txt
python -m unittest discover -s tests -v
python -m PyInstaller -y -w -D --name Daras --add-data ui:ui --collect-all llama_cpp noche.py
```

Coloca el modelo [Qwen2.5 1.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) con nombre qwen.gguf junto al ejecutable o junto al paquete .app. SHA-256 esperado `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`. No se descarga al abrir. Los artefactos de CI se construyen sin pesos y requieren esa copia antes de su distribución.

## Licencias y alcance

Código MIT. Qwen se distribuye bajo Apache 2.0. Qt y PySide6 se enlazan dinámicamente bajo LGPLv3. Lucide incluye licencia en ui. Consulta [el prototipo anterior](docs/LEGACY.md) y [la auditoría](docs/STABILITY_AUDIT.md).

Faltan validación de red completa, aprendizaje neuronal continuo, migración de datos históricos, cifrado, voz, integración de arranque y edición booteable. Las respuestas pueden contener errores. No es una versión estable.
