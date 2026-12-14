# Guía de uso de escritorio · Edición de desarrollo

Extrae la carpeta completa en una unidad con escritura y ejecución. Abre Daras con doble clic. Qwen, E5 y Vosk se cargan localmente. Para voz en Linux se utilizan las herramientas del sistema arecord y espeak-ng. La primera transcripción y la primera pregunta pueden tardar más mientras se cargan los modelos. El botón del micrófono solicita permiso por grabación. Pulsa de nuevo para finalizar. El botón de altavoz lee la última respuesta en español.

## Consultas locales

Envía los siguientes ejemplos en un chat normal, con la investigación web apagada. La aplicación pide confirmación antes de aplicar cambios.

- Crea una tarea estudiar inglés mañana a las 18:00 prioridad alta cada semana
- Crea un evento tutoría 2027-03-10 a las 10:30
- Mi agenda
- Mueve la tarea 1 mañana a las 12:00
- Completa tarea 1
- Recuerda: prefiero explicaciones con ejemplos
- Corrige: mi asignatura preferida es física

Usa el número de la entrada que indique tu agenda. Las fechas se interpretan con la hora local. Si omites la hora se toman las 09:00. Los avisos requieren la aplicación abierta. Completar una tarea detiene sus próximas repeticiones. El intercambio ICS se limita a títulos y fechas. No exporta reglas de recurrencia ni alarmas. No importes calendarios de origen dudoso.

## Estudio y búsqueda

En Estudios abre Exámenes, progreso y repaso. Crea fichas por asignatura, responde al examen y consulta la próxima fecha de repaso. La corrección compara la respuesta exacta sin distinguir mayúsculas. Planificar sesiones añade un evento diario desde mañana a las 18:00. Para una explicación razonada, lleva el ejercicio al chat y comprueba la respuesta.

En Investigación abre Cola y programación. Autoriza solo temas públicos. Cada entrada autoriza una consulta y el almacenamiento de los extractos. Pausar o quitar descarta una respuesta pendiente, aunque la solicitud enviada puede terminar. Quitar de la cola no borra el conocimiento guardado en Investigación. Usa su papelera por separado. Un chat temporal omite estas fuentes. No entregues credenciales ni datos privados a la búsqueda. Los contenidos externos pueden ser erróneos.

## Privacidad y recuperación

Activa Configuración → Seguridad y copias. Antes de migrar una base existente conserva una copia protegida con la aplicación cerrada. La contraseña debe tener diez caracteres como mínimo. La siguiente visita a Seguridad permite exportar una copia cifrada. El cierre automático por inactividad se configura en minutos. Los borradores no enviados se pierden al cerrar. Para restaurar, cierra la aplicación, aparta espacio.sqlite3 y coloca una copia del respaldo con el nombre espacio.sqlite3 junto al ejecutable. Usa la contraseña de esa copia. La restauración explícita recupera el estado de ese día, incluso registros borrados posteriormente. No hay recuperación de contraseña ni restauración automática.

La base cifrada se descifra en memoria y se reescribe al guardar. Requiere RAM y espacio adicional para bases grandes. El cifrado no cubre archivos exportados, intercambio de memoria del sistema ni copias anteriores sin cifrar. El desgaste y la reasignación de bloques de memorias flash impiden garantizar borrado físico por sobrescritura. Cierra la ventana y expulsa la unidad correctamente.
