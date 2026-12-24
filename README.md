# gpdftk

![Logotipo de gpdftk](gpdftk.png)

Interfaz gráfica en español para [PDFtk](https://www.pdflabs.com/tools/pdftk-the-pdf-toolkit/). Permite trabajar con documentos PDF desde una ventana compacta y moderna, con un logotipo y una familia de iconos renovados.

La versión actual está migrada a **Python y Tkinter** y se distribuye bajo **GPL-3.0 o posterior**.

## Capturas

### Ventana principal

![Ventana principal de gpdftk](docs/capturas/interfaz.png)

### Animación: intercalar páginas

![Animación que muestra cómo intercalar páginas impares y pares](docs/capturas/uso-intercalar.gif)

### Manual integrado

![Manual de usuario integrado de gpdftk](docs/capturas/manual.png)

## Documentación

- **[Manual de usuario](docs/manual-usuario.md)**: instalación, todas las operaciones, seguridad y solución de problemas.
- **[Empaquetado para Ubuntu](debian/README.source)**: construcción de paquetes binarios y fuente para Noble y Jammy, y publicación en PPA.
- **[Licencia](LICENSE)**: texto completo de GNU GPL versión 3.

## Instalación en Ubuntu

Cuando el paquete esté publicado en el PPA:

```bash
sudo add-apt-repository ppa:PROPIETARIO/PPA
sudo apt update
sudo apt install gpdftk
```

También puede instalar un paquete descargado. Use el archivo correspondiente a su versión de Ubuntu:

```bash
# Ubuntu 24.04 Noble
sudo apt install ./gpdftk_0.5.1-0ubuntu1~noble_all.deb

# Ubuntu 22.04 Jammy
sudo apt install ./gpdftk_0.5.1-0ubuntu1~jammy_all.deb
```

El paquete instala `/usr/bin/gpdftk`, una entrada en el menú de aplicaciones, el manual de usuario y una página de manual. Declara como dependencias Python 3.10 o posterior, `python3-tk` y `pdftk-java | pdftk`.

## Uso rápido

1. Inicie **gpdftk** desde el menú de aplicaciones o con `gpdftk` en una terminal.
2. Pulse una operación.
3. Seleccione el PDF de origen y revise el destino generado automáticamente.
4. Configure las opciones y pulse **Aplicar**.

La ventana principal incluye:

- Comprimir y descomprimir PDF.
- Ajustar permisos y reparar documentos.
- Dividir y unir archivos.
- Extraer o eliminar páginas.
- Encriptar y desencriptar documentos.
- Añadir marcas de agua.
- Cambiar la orientación de páginas.
- Editar título, autor, asunto y palabras clave de los metadatos.
- Intercalar las páginas de dos PDF, por ejemplo impares y pares.
- Numerar páginas con formato, intervalo, posición y apariencia configurables.
- Agregar cabeceras y pies personalizados con texto, fecha, nombre del archivo y numeración.

Pulse **Manual** o use **Alt+M** para consultar la guía dentro de la aplicación, sin necesidad de conexión.

Las operaciones sobre el documento las realiza PDFtk; la numeración, las cabeceras y los pies generan primero sus capas con ReportLab. La interfaz valida los datos, muestra sus errores y solo confirma el proceso cuando termina correctamente.

> **Permisos y seguridad:** para que PDFtk aplique restricciones, el diálogo de permisos genera el destino con cifrado de 128 bits y contraseñas vacías. No es una protección fuerte; para proteger con clave utilicen **Encriptar archivo PDF**. Consulte las recomendaciones del [manual](docs/manual-usuario.md#59-encriptar-archivo-pdf).

## Ejecutar desde el código fuente

Requisitos: Python 3.10 o posterior, Tkinter y PDFtk disponible como `pdftk` en el `PATH`. La numeración, las cabeceras y los pies también requieren ReportLab y DejaVu Sans.

```bash
python3 run_gpdftk.py
```

También:

```bash
python3 -m gpdftk
```

En Ubuntu, las dependencias de la numeración se instalan con `sudo apt install python3-reportlab fonts-dejavu-core`. El paquete Debian las declara automáticamente; las demás operaciones no necesitan paquetes Python de terceros.

## Paquetes para Noble y Jammy

El directorio `debian/` usa debhelper y formato fuente `3.0 (quilt)` para construir:

- Paquete binario `all` para Ubuntu 24.04 Noble y Ubuntu 22.04 Jammy.
- Paquetes fuente (`.dsc`, tarball original, tarball Debian y `_source.changes`) para subir al PPA.

Los artefactos se generan sin firma. El firmado y la subida se realizan después con `debsign` y `dput`; las instrucciones completas están en [`debian/README.source`](debian/README.source).

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Las 54 pruebas unitarias no necesitan pantalla gráfica ni una instalación de PDFtk. Las de numeración, cabeceras y pies necesitan ReportLab.

## Estructura

- `gpdftk/pdf.py`: construcción, validación y ejecución de comandos PDFtk.
- `gpdftk/ui.py`: ventana principal, diálogos y recursos gráficos.
- `gpdftk/palette.py`: paleta de colores de la interfaz.
- `gpdftk/manual.py`: carga y formato del manual integrado.
- `gpdftk/numbering.py`: generación de capas de numeración con ReportLab.
- `gpdftk/headers.py`: generación de cabeceras y pies personalizados.
- `run_gpdftk.py`: lanzador directo y punto de entrada instalado.
- `docs/manual-usuario.md`: manual completo en español.
- `icons/`: logotipo y iconos SVG editables, además de `render.sh` para regenerar los PNG.
- `imagenes/`: iconos PNG de 32×32 utilizados por la interfaz.
- `gpdftk.png`: logotipo de 48×48 utilizado por la aplicación.
- `debian/`: empaquetado para Noble y Jammy.
- `tests/`: pruebas unitarias.

## Licencia y créditos

Proyecto distribuido bajo **GPL-3.0 o posterior**. La aplicación Gambas original fue creada por **Esteban M. Navas Martín**; la migración a Python se realiza con colaboradores del proyecto.
