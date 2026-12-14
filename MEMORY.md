# Memoria y continuidad

Los mensajes originales viven en turns y conservan el orden. La ventana abre las 40 entradas recientes. El usuario puede ampliar el tramo visible en bloques de 40. Una consulta al modelo utiliza hasta diez mensajes recientes, preferencias, referencias y extractos sujetos al presupuesto de tokens. El modelo base conserva una ventana de 4096 tokens.

Con SQLite FTS5, un índice de contenido externo enlaza a los identificadores originales. Los disparadores mantienen las altas y bajas. Al preparar contexto se procesan solo los bloques pendientes de esa conversación, por intervalos de 32 identificadores y grupos superiores de 512. Los extractos son heurísticos y priorizan objetivos y decisiones. El número de entradas por bloque varía si se intercalan conversaciones. Sin FTS5 se utiliza un tramo textual acotado y no se generan esos bloques.

Por defecto, otro chat no puede recuperar fragmentos de esta conversación. La autorización se concede por origen en el menú de tres puntos. La búsqueda entre chats autorizados utiliza términos, no acceso total al historial. Las notas de Memoria se administran por separado y disponen de procedencia, fecha, confianza declarada, orden de relevancia y permiso. La confianza no es una verificación de hechos. La memoria episódica y procedimental completa sigue pendiente.

Eliminar un chat elimina sus turnos, metadatos e índices derivados. No modifica exportaciones, copias, respuestas de otros chats ni datos que alguien haya utilizado en un entrenamiento externo.
