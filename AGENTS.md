# Desarrollo de DARAS

El punto de entrada actual es noche.py. Trabaja sobre la aplicación de escritorio Qt 6. El ejecutable de la raíz y Cerebro pertenecen a la versión histórica. No uses la base de un usuario para pruebas. Conserva los permisos, el modo temporal y la separación entre contenido recuperado y órdenes de usuario.

Las migraciones deben poder abrir bases de la edición anterior sin borrar originales. Usa Store.transaction para las escrituras agrupadas. Al añadir tablas derivadas, prueba el borrado en cascada y la reapertura con y sin contraseña. No incluyas modelos, perfiles, notas personales, claves ni registros de usuarios en Git o los paquetes.

Ejecuta la batería de [pruebas](TEST_REPORT.md) y registra el alcance exacto en IMPLEMENTATION_STATUS.md. Distingue la compilación, el ensayo en CI, la ejecución local y la prueba en hardware físico. Cambiar distribucion/LINUX_VERSION en main activa la publicación preliminar de Linux tras sus comprobaciones. No reutilices una etiqueta ya publicada.
