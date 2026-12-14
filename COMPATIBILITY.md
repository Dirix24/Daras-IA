# Compatibilidad

| Destino | Evidencia | Pendiente |
| --- | --- | --- |
| Linux x86-64 | Linux Core en ASUS X550LC, escritorio 1366 × 768. Interfaz Qt, almacenamiento, inferencia, OCR y exportaciones. | USB físico, audio real, otros equipos y uso prolongado |
| Linux ARM64 | Compilación y pruebas de la edición anterior | Probar Core en hardware real |
| Windows x64 | Pruebas de código con Qt nativo, incluida lectura de PDF. Compilación anterior | Ejecución física, Core y firma |
| Windows ARM64 | Pruebas y compilación anteriores tras habilitar GGML_NATIVE en MSVC | Ejecución física y control de las extensiones de CPU |
| macOS Intel y Apple Silicon | Compilación anterior en ambos destinos. Pruebas posteriores de código en CI | Core, firma, notarización y hardware real |

[Compilaciones anteriores](https://github.com/Dirix24/Daras-IA/actions/runs/49362893496) · [Windows ARM64 corregido](https://github.com/Dirix24/Daras-IA/actions/runs/49362975391)

El OCR empaquetado está dirigido a Linux x86-64. Las compilaciones de otras arquitecturas no garantizan disponibilidad de los mismos componentes. El hardware de referencia se evaluó con el modelo ligero, no con todos los modelos posibles.
