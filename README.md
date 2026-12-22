# gpdftk

Interfaz gráfica en español para las operaciones habituales de PDFtk. El proyecto conserva las fuentes originales en Gambas y los recursos gráficos, y ahora incluye una versión migrada a Python con Tkinter.

## Requisitos

- Python 3.10 o posterior, con el módulo Tkinter. En Debian y Ubuntu se instala con el paquete `python3-tk`.
- PDFtk, ejecutable como `pdftk` y disponible en el `PATH`. En distribuciones que empaquetan la implementación Java, el paquete suele llamarse `pdftk-java`.

No se necesitan paquetes Python de terceros.

## Ejecutar

Desde la raíz del repositorio:

```bash
python3 run_gpdftk.py
```

También se puede iniciar con:

```bash
python3 -m gpdftk
```

La ventana principal conserva la distribución original de cuatro columnas y tres filas, los textos en español y los iconos de `imagenes/`. Cada botón abre el diálogo correspondiente para comprimir, descomprimir, ajustar permisos, reparar, dividir, unir, extraer, eliminar, encriptar, desencriptar, añadir una marca de agua o cambiar la orientación de páginas.

Las operaciones sigue realizándolas PDFtk. La interfaz valida los archivos y los intervalos, muestra la salida de error del programa y solo confirma la operación cuando PDFtk termina correctamente.

Para que PDFtk aplique los permisos, el diálogo correspondiente genera el destino con cifrado de 128 bits y contraseñas vacías; así se conserva el diseño original, que no solicita claves en esta operación.

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas de la lógica no necesitan una pantalla gráfica ni una instalación de PDFtk.

## Estructura

- `gpdftk/pdf.py`: construcción, validación y ejecución de comandos PDFtk.
- `gpdftk/ui.py`: ventana principal, diálogos y recursos gráficos.
- `gpdftk/__main__.py`: entrada de `python3 -m gpdftk`.
- `run_gpdftk.py`: lanzador directo.
- `tests/`: pruebas unitarias de la lógica.
- `imagenes/` y `gpdftk.png`: recursos originales, reutilizados sin modificaciones.
- Archivos `.class`, `.form`, `.module` y `gpdftk.gambas`: versión Gambas original, conservada como referencia.
