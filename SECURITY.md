# Seguridad y recuperación

La base convencional se guarda en SQLite sin cifrar. Con contraseña se deriva una clave con scrypt y sal aleatoria, y se protege una instantánea con [Fernet](https://cryptography.io/en/latest/fernet/). El proceso trabaja sobre una copia descifrada en memoria. Guarda en un archivo temporal del mismo directorio, sincroniza el archivo y sustituye el anterior. Si falla el reemplazo, vuelve a cargar la última instantánea autenticada. El coste crece con el tamaño total de la base y puede requerir varias veces su tamaño en RAM. No se garantiza durabilidad frente a pérdida eléctrica durante la actualización del directorio.

Un bloqueo QLockFile protege la apertura normal por dos procesos en la misma ruta. Mantén una copia externa verificada. La restauración es manual, con la aplicación cerrada. Una contraseña perdida no se recupera. No guardes credenciales en las notas, archivos de código ni mensajes. Consulta el [procedimiento](docs/USO.md).

La herramienta de código no ejecuta archivos. XLSX guarda contenido como cadenas, incluso cuando empieza por un signo igual. La importación limita tamaño de entrada, volumen de ZIP y píxeles. No es una caja de aislamiento de documentos. No uses adjuntos no confiables. El texto externo puede inducir salidas incorrectas del modelo. La lista de destinos, el consentimiento por tema y la separación de acciones reducen riesgos, pero no garantizan inmunidad frente a instrucciones maliciosas.

La verificación SHA-256 detecta diferencias frente al manifiesto de referencia. No sustituye una firma. No se ha implementado actualización remota con firma ni un almacén independiente de credenciales.
