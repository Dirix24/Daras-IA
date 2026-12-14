# Auto Connect de sesión

El agente independiente de [conectar.py](conectar.py) usa la ventana Qt del sistema. Se compila aparte con PyInstaller. En Linux se probó su arranque sin pantalla y se verificó la lógica de montaje con dispositivos simulados. Aún no se distribuye para uso automático en equipos reales.

1. Abre AutoConnect desde el equipo autorizado. Selecciona la carpeta portable de una unidad distinta de la raíz del sistema. Comprueba su procedencia antes de aceptar.
2. Espera la verificación de los archivos. Con la ventana abierta, el agente comprueba cada dos segundos el dispositivo, la ruta, el sistema de archivos y el nombre del volumen.
3. Tras desconectar y reconectar, el agente compara las huellas SHA-256 de los archivos y los destinos de los enlaces internos. La base personal, sus archivos auxiliares y el bloqueo pueden cambiar. Si cambia un componente de la distribución, el permiso se revoca.
4. Revoca con el botón o cierra la ventana. La autorización se mantiene solo en memoria. No hay servicios instalados ni arranque al iniciar sesión. El programa ya abierto se cierra por separado.

Un cambio de letra o ruta impide la detección. La identidad de montaje no equivale a una identidad criptográfica del dispositivo ni protege frente a cambios entre comprobación y apertura. No autorices unidades ajenas. Faltan pruebas físicas, instalación persistente voluntaria y verificación del agente empaquetado en Windows y macOS.
