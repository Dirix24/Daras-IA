# Edición de arranque · pendiente

El ZIP portable requiere un sistema anfitrión. No es una ISO ni debe grabarse como imagen de disco. No se ha construido ni validado una edición arrancable.

Debian Live es la primera base a ensayar por sus herramientas de composición reproducible. MX Linux es candidato por afinidad con el equipo de referencia. No se ha verificado una base MAJIX-OS mantenida ni una cadena de construcción reproducible. No se han comparado tiempos o controladores. El entorno de prueba carecía de live-build y qemu-system-x86_64 instalados.

El ensayo pendiente debe utilizar almacenamiento virtual desechable y validar arranque BIOS y UEFI por separado, persistencia cifrada, recuperación tras cortes, controladores, red opcional y ausencia de escrituras en discos del anfitrión. Secure Boot exige validar la cadena de firma. Una imagen x86-64 no es una imagen nativa para Apple Silicon. No hay instrucciones de grabación para una imagen inexistente ni se han preparado dispositivos físicos.
