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

## Edición Linux · Aula y aprendizaje

Abre **Estudios → Práctica adaptativa**. Elige una de las cinco materias o una práctica combinada. La rueda numérica permite elegir entre 3 y 30 preguntas. Escribe la respuesta, pulsa Intro y lee la explicación antes de pasar a la siguiente. En fracciones se aceptan formas equivalentes y decimales exactos. La progresión por materia usa dos aciertos seguidos en el mismo nivel para subir y un fallo para bajar, con límites del 1 al 4.

El progreso se calcula sobre las últimas ocho respuestas por materia. Se guardan aciertos, nivel y fechas, sin almacenar las respuestas escritas en el aula. Añadir plan a la agenda reparte las sesiones según errores y repasos pendientes. Se pueden elegir entre 1 y 60 días y la hora. Los niveles se recalculan al practicar. La agenda conserva el plan ya creado. Las fichas personalizadas siguen disponibles en el otro menú de Estudios.

**Configuración → Informe de aprendizaje** abre un resumen local de notas, datos repetidos y posibles discrepancias. La aplicación consolida el primer día de uso y al cambiar de día mientras esté abierta. El informe también permite actualizarlo al momento. Solo se indexan notas de Memoria, Biblioteca e Investigación. Si dos preferencias tienen la misma clave, se usa la más reciente. Revisa las discrepancias en Memoria. No se eliminan tus textos originales al deduplicar el índice.

Al programar una investigación, 0 significa una sola consulta. Con otro valor se vuelve a consultar el tema autorizado cada cierto número de días. La repetición necesita que la aplicación esté abierta. Los informes indican dominios, extractos, cifras y palabras comunes. El número de dominios no equivale al número de fuentes independientes. Una URL distinta puede repetir la misma noticia.

**Configuración → Voz y conversación** permite elegir voz de lectura y volumen. Con arecord, eSpeak NG y Vosk español disponibles se puede autorizar una conversación de hasta cinco intervenciones locales. Di «parar» o pulsa el micrófono para terminar. El modo no admite adjuntos ni investigación web. No se ha certificado la captura física en todos los equipos. El reconocimiento es en español aunque cambies el idioma de lectura.

**Configuración → Modelo y recursos** indica qué se elegiría en una nueva carga. La primera consulta neuronal carga Qwen por defecto. Opcionalmente puedes colocar pesos locales GGUF compatibles con ChatML en modelos/chatml. Instala solo archivos procedentes de una fuente de confianza. La aplicación intenta utilizar el mayor que cumpla el margen estimado de memoria y vuelve a Qwen si no se puede inicializar. Reinicia para cambiar de modelo. La selección por tamaño no mide calidad. Con poca batería se prioriza el modelo incluido y un solo hilo.

## Linux Core · Herramientas nuevas

- **Mi día** reúne agenda, pendientes, objetivos, hábitos, proyectos, estudio e investigación. Activa las categorías que te interesen. La cifra semanal cuenta las respuestas de práctica de los últimos siete días. Los hábitos son listas manuales.
- **Historial**. En los tres puntos de un chat puedes renombrar, fijar, agrupar, exportar o compartir el contexto con otros chats locales. La autorización se concede por conversación de origen. Revocarla impide recuperaciones futuras, pero no borra respuestas ya generadas en otros chats. En Configuración puedes desactivar el historial de chats nuevos o eliminar varias conversaciones. Las antiguas se mantienen salvo borrado explícito.
- **Memoria**. Selecciona un recuerdo y abre Permisos. Puedes cambiar procedencia, confianza declarada, prioridad y uso en respuestas. Desactivar la memoria en Configuración afecta a recuerdos personales. No desconecta las fuentes de Biblioteca e Investigación. Usa un chat temporal si quieres omitir todas las fuentes guardadas. Una copia exportada se guarda sin cifrar.
- **Documentos**. Usa el clip para adjuntar una imagen, EPUB, documento o código. La Biblioteca permite guardarlos de forma persistente. El límite es de 24 MB y dos millones de caracteres. PDF admite extracción textual de las primeras 100 páginas y OCR español en las primeras 20 sin texto. La importación de EPUB usa el orden de los archivos HTML. OCR no interpreta fotografías, geometría ni gráficos y puede fallar en manuscritos. No importes documentos de origen dudoso.
- **Exportar**. El icono de documento bajo una respuesta exporta el último texto. El menú del chat permite exportar todo el historial, aunque no esté visible completo. Hay salidas PDF, DOCX, Markdown, texto, XLSX y PPTX. La exportación es textual, sin reproducir el diseño de origen. La hoja separa columnas por delimitadores y conserva fórmulas como texto.
- **Programación**. El icono de código de la barra superior abre un archivo autorizado de hasta 500 kB. Edita el borrador, compara con el original, revisa la sintaxis de Python, o pide una explicación al modelo local en un chat temporal. Revisa antes de enviar. No ejecuta programas ni modifica el original.
- **Cálculos**. Prueba «media de 2 4 9», «mediana: 1 4 8 10», «1,5 km en m» y «2028-02-28 + 1 día». El cálculo trabaja con números racionales y fechas del calendario.

## Chat híbrido en Linux

Pulsa el botón del globo en el chat. **Automático** comprueba la memoria, la biblioteca, la antigüedad de las fuentes y señales de incertidumbre. **Offline** impide iniciar búsquedas, incluidas las programadas. **Investigación** amplía la búsqueda a fuentes académicas y permite confirmar una consulta puntual. El chat temporal permanece offline. Las consultas de red ya enviadas no se pueden retirar.

En **Autorizar temas públicos** escribe un tema público por línea, por ejemplo «sistema solar» o «fotosíntesis». La autorización persiste en la base local. Solo se envía el tema literal que coincida con la pregunta, nunca el historial, adjuntos ni notas. Al autorizar únicamente «sistema solar» puedes preguntar por su composición sin enviar todo el mensaje. Para investigaciones puntuales fuera de esa lista, revisa el texto antes de confirmar. Los temas que requieran otras palabras clave se autorizan por separado.

Activa **Guardar y actualizar fuentes autorizadas** para guardar referencias en Investigación y permitir que se consulten de nuevo al superar siete días mientras la aplicación esté abierta y en línea. Sin esa opción podrás aceptar el guardado caso por caso. El historial normal incluye la respuesta y sus referencias. Eliminar un chat no elimina las notas guardadas por separado. **Revocar Internet y pausar búsquedas** borra la autorización y pausa la cola.

Para memorizar un dato escribe «Recuerda que estoy estudiando mecánica». Para gestionarlo abre Memoria. Para organizarte prueba «Avísame mañana a las 16 para repasar», «Crea un proyecto llamado Taller» y «¿Qué tengo mañana?». Revisa los cambios antes de confirmarlos.

La detección de incertidumbre es heurística. No todas las preguntas disponen de fuentes útiles o fechadas. Comprueba los enlaces y los datos importantes. Dos referencias pueden compartir origen.

## Laboratorio y memoria

En un chat normal con memoria activa puedes decir «Recuerda que estoy estudiando mecánica», «¿Qué estudio?» y «Organiza mi semana». La propuesta de siete días deja intacta la agenda. «Deshacer» retira la última creación local disponible. El historial sigue guardado y se elimina por separado. Los datos sensibles y los cambios importantes requieren confirmación.

El globo permite elegir Normal, Automático, Profundo, Investigación u Offline. Profundo añade una segunda lectura local a las respuestas libres y amplía la búsqueda si has autorizado el tema. Las revisiones pueden equivocarse. Para trabajar sin búsquedas elige Offline. Revocar elimina los permisos públicos.

En Laboratorio escribe un objetivo y pulsa Añadir a la cola. Puedes volver al chat, pausar, reanudar, cancelar o eliminar ensayos. El chat tiene prioridad. Las interrupciones reinician el ensayo desde el principio. Los roles comparten Qwen por turnos. Solo Guardar verificado incorpora un cálculo comprobado en Biblioteca. Los textos de prueba se conservan en la base local. No incluyas secretos en los objetivos. El programa no descarga modelos ni entrena automáticamente.
