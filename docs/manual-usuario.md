# Manual de usuario de gpdftk

## 1. Introducción

gpdftk es una interfaz gráfica en español para [PDFtk](https://www.pdflabs.com/tools/pdftk-the-pdf-toolkit/). Permite realizar operaciones habituales sobre documentos PDF sin escribir comandos en una terminal.

Esta versión está migrada a Python y Tkinter. Conserva la distribución de operaciones y los textos de la aplicación Gambas original, creada por Esteban M. Navas Martín, y presenta botones compactos, una paleta de colores moderna y una familia de iconos renovada.

## 2. Requisitos

- Ubuntu 24.04 Noble o Ubuntu 22.04 Jammy para los paquetes preparados.
- Python 3.10 o posterior.
- Tkinter, proporcionado en Ubuntu por el paquete `python3-tk`.
- PDFtk, proporcionado habitualmente por `pdftk-java`. En Ubuntu puede ser necesario tener habilitado el componente `universe`.
- ReportLab y DejaVu Sans, necesarios para numerar páginas y agregar cabeceras o pies. En Ubuntu se instalan con `python3-reportlab` y `fonts-dejavu-core`.

El paquete declara estas dependencias para que APT pueda instalarlas automáticamente.

## 3. Instalación

### Desde el PPA

Cuando el paquete esté publicado, sustituya `PROPIETARIO` y `PPA` por los valores correspondientes:

```bash
sudo add-apt-repository ppa:PROPIETARIO/PPA
sudo apt update
sudo apt install gpdftk
```

### Desde un archivo `.deb`

Descargue el paquete correspondiente a su versión de Ubuntu y, desde el directorio que lo contiene, ejecute:

```bash
# Ubuntu 24.04 Noble
sudo apt install ./gpdftk_0.5.1-0ubuntu1~noble_all.deb

# Ubuntu 22.04 Jammy
sudo apt install ./gpdftk_0.5.1-0ubuntu1~jammy_all.deb
```

APT resolverá las dependencias si están disponibles en los repositorios configurados.

### Desde el código fuente

Con Python, Tkinter y PDFtk instalados:

```bash
python3 run_gpdftk.py
```

También puede ejecutar:

```bash
python3 -m gpdftk
```

## 4. Inicio y ventana principal

Abra **gpdftk** desde el menú de aplicaciones o ejecute en una terminal:

```bash
gpdftk
```

La ventana principal organiza las operaciones en una cuadrícula de cuatro columnas y cuatro filas. En la parte inferior están **Acerca de**, **Manual** y **Salir**.

Pulse **Manual** o use **Alt+M** para abrir esta guía dentro de la aplicación. El lector permite desplazarse por los encabezados, listas y ejemplos, y funciona sin conexión tanto desde el código fuente como desde el paquete instalado.

Para realizar una operación:

1. Pulse el botón correspondiente.
2. Seleccione el PDF de origen con el botón de carpeta.
3. Revise el destino generado automáticamente o cámbielo con el selector.
4. Complete las opciones propias de la operación.
5. Pulse **Aplicar**, o el botón con el nombre de la operación.
6. Espere el mensaje **Proceso concluido**.

La aplicación no confirma el éxito si PDFtk termina con un error. En ese caso muestra el detalle devuelto por PDFtk y mantiene el diálogo abierto para que pueda corregir los datos.

Como medida de protección, el destino debe ser diferente del archivo de origen. Los selectores no muestran archivos ni directorios ocultos cuyo nombre comience por punto.

## 5. Operaciones

### 5.1. Comprimir archivo PDF

Reduce el tamaño de los flujos internos del PDF mediante la opción `compress` de PDFtk.

- Destino predeterminado: `nombre_comprimido.pdf`.
- La compresión no garantiza una reducción apreciable si el documento ya está comprimido o contiene principalmente imágenes.

### 5.2. Descomprimir archivo PDF

Expande los flujos internos mediante `uncompress`.

- Destino predeterminado: `nombre_descomprimido.pdf`.
- El archivo resultante puede ocupar más espacio.

### 5.3. Ajustar permisos

Permite seleccionar las operaciones que PDFtk autoriza en el documento de destino:

- Impresión con calidad degradada.
- Impresión con la mayor calidad.
- Modificación del contenido.
- Concatenación con otros documentos.
- Copia de texto e imágenes.
- Modificación de comentarios y anotaciones.
- Relleno de formularios.
- Todos los privilegios.

- Destino predeterminado: `nombre_permisos.pdf`.

**Importante:** PDFtk solo aplica estas restricciones si especifica cifrado. Por eso esta operación genera el destino con cifrado de 128 bits y contraseñas vacías, sin añadir campos al diseño original. Al quedar la contraseña de propietario vacía, las restricciones no deben considerarse una protección fuerte. Para proteger un documento con una clave, utilice **Encriptar archivo PDF**.

### 5.4. Reparar archivo PDF

Reescribe el documento mediante PDFtk, lo que puede resolver problemas estructurales de algunos PDF dañados.

- Destino predeterminado: `nombre_reparado.pdf`.
- No puede recuperar contenido que falte ni reparar cualquier tipo de corrupción.

### 5.5. Dividir archivo PDF

Separa cada página en un PDF independiente mediante la operación `burst`.

1. Seleccione el PDF de origen.
2. Elija el directorio de destino. Si no existe, la aplicación lo crea.
3. Pulse **Dividir**.

Los archivos se denominan `pagina_01.pdf`, `pagina_02.pdf`, etc. PDFtk también puede generar un archivo `doc_data.txt` con metadatos del documento.

### 5.6. Unir archivos PDF

Combina varios PDF en uno solo.

1. Pulse la carpeta de **Archivos PDF**.
2. Seleccione todos los documentos que desea unir.
3. Revise en el campo de origen el orden en que aparecerán.
4. Compruebe el destino y pulse **Unir**.

- Destino predeterminado: `primer_archivo_union.pdf`.
- Los caminos se pasan a PDFtk como argumentos independientes, por lo que se admiten espacios en los nombres.

### 5.7. Extraer páginas de un PDF

Crea un documento nuevo con un intervalo de páginas.

- **Desde:** primera página del intervalo; el valor inicial es 1.
- **Hasta:** última página. Si se deja vacío, se utiliza la última página del documento.
- **Seleccionar:** todas, pares o impares.
- **Orden:** normal o inverso. El orden inverso invierte las páginas dentro del intervalo.

- Destino predeterminado: `nombre_seleccion.pdf`.

Ejemplos:

- `Desde 2`, `Hasta vacío`, todas y normal: páginas 2 hasta el final.
- `Desde 1`, `Hasta 10`, pares: páginas 2, 4, 6, 8 y 10.
- `Desde 1`, `Hasta 5`, todas e inverso: páginas 5, 4, 3, 2 y 1.

### 5.8. Borrar páginas de un PDF

Elimina un intervalo y conserva las páginas anteriores y posteriores.

- **Desde:** primera página que desea eliminar.
- **Hasta:** última página que desea eliminar. Vacío significa la última página del documento.
- Destino predeterminado: `nombre_modificado.pdf`.

No se puede eliminar el documento completo. Si desea conservar solo algunas páginas, utilice **Extraer páginas de un PDF**.

### 5.9. Encriptar archivo PDF

Protege el documento de destino con una contraseña de usuario, una de propietario o ambas.

- **Usuario:** controla la apertura del documento.
- **Propietario:** controla los permisos y la configuración de seguridad.
- **40 bits:** opción antigua para compatibilidad; no recomendada para información sensible.
- **128 bits:** ofrece más fuerza que 40 bits, pero sigue siendo un cifrado antiguo. Para datos especialmente sensibles, considere herramientas modernas con AES-256.

- Destino predeterminado: `nombre_encriptado.pdf`.

Recomendaciones:

- Establezca una contraseña de propietario además de la de usuario.
- No use contraseñas que ya use en otros servicios.
- Compruebe que puede abrir el archivo resultante antes de borrar el original.
- Las contraseñas se transmiten a PDFtk como argumentos del proceso. En equipos multiusuario, un administrador podría inspeccionarlas durante la operación.

### 5.10. Desencriptar archivo PDF

Genera una copia sin el cifrado del original cuando se proporciona una contraseña válida.

- Destino predeterminado: `nombre_desencriptado.pdf`.
- Introduzca la contraseña de propietario o la contraseña que PDFtk acepte para esa operación.
- Solo debe desencriptar documentos que esté autorizado a modificar.

### 5.11. Añadir marca de agua

Inserta un PDF como fondo de otro documento.

1. Seleccione el documento que desea modificar.
2. Seleccione el PDF que contiene la marca de agua.
3. Compruebe el destino y pulse **Aplicar**.

- Destino predeterminado: `nombre_modificado.pdf`.
- Es recomendable que ambos PDF tengan el mismo tamaño de página.
- Al utilizarse como fondo, la marca puede quedar oculta por contenido opaco del documento original.

### 5.12. Orientación de páginas

Cambia la rotación de un intervalo sin alterar el resto del documento.

- **Desde / Hasta:** intervalo que desea modificar. Vacío en **Hasta** significa la última página.
- **Orientación:** 0°, 90°, 180° o 270°.
- Destino predeterminado: `nombre_modificado.pdf`.

La operación ajusta la rotación indicada en la estructura del PDF; los visores deben respetarla al mostrar o imprimir las páginas.

### 5.13. Editar metadatos

Permite consultar y modificar el título, el autor, el asunto y las palabras clave del documento mediante `dump_data` y `update_info` de PDFtk.

1. Pulse **Metadatos**.
2. Seleccione el PDF con el botón de carpeta. La aplicación leerá y mostrará sus metadatos actuales.
3. Modifique los campos que necesite. Puede dejar un campo vacío para borrar su valor.
4. Revise el destino y pulse **Guardar**.

- Destino predeterminado: `nombre_metadatos.pdf`.
- El selector de origen es de solo lectura para garantizar que los campos corresponden al documento seleccionado.
- Los valores se escriben en una sola línea; no se admiten saltos de línea.
- Si PDFtk no puede leer el documento, se muestra el error y no se modifica el original.

### 5.14. Intercalar páginas (shuffle)

Alterna las páginas de dos documentos. Es útil para reunir en un solo documento las páginas impares y las pares obtenidas al escanear por separado las dos caras.

1. Pulse **Intercalar páginas**.
2. Seleccione exactamente dos PDF. El primero será A y el segundo B; para un escaneado habitual, seleccione primero las impares y después las pares.
3. Revise el destino y pulse **Intercalar**.

El orden resultante es A1, B1, A2, B2, y así sucesivamente. Si un documento tiene más páginas, las sobrantes se añaden al final.

- Destino predeterminado: `primer_archivo_intercalado.pdf`.
- Si las páginas pares se escanearon en orden inverso, invierta antes ese PDF con **Extraer páginas de un PDF** y la opción de orden inverso.
- La operación equivalente en terminal es:

```bash
pdftk A=impares.pdf B=pares.pdf shuffle A B output completo.pdf
```

### 5.15. Numerar páginas

Superpone un número en cada página mediante una capa generada con ReportLab y aplicada con `multistamp` de PDFtk.

1. Pulse **Numerar páginas**.
2. Seleccione el PDF. La aplicación leerá el número, las dimensiones y la rotación de sus páginas.
3. Escriba el formato. Use `{page}` para el número de página y `{total}` para el total del documento; el valor inicial es `Página {page} de {total}`.
4. Indique el intervalo, la posición horizontal, el pie o la cabecera, el tamaño, el margen y el color `#RRGGBB`.
5. Revise el destino y pulse **Numerar**.

- Destino predeterminado: `nombre_numerado.pdf`.
- La numeración corresponde a la posición real de cada página en el documento.
- Las páginas fuera del intervalo no reciben texto.
- El tamaño debe estar entre 6 y 72 puntos y el margen no puede ser negativo.
- Esta primera versión rechaza las páginas rotadas. Puede normalizarlas antes con **Orientación de páginas**.
- El PDF auxiliar se elimina al terminar, tanto si la operación tiene éxito como si falla.

### 5.16. Agregar cabeceras y pies personalizados

Permite escribir una cabecera, un pie o ambos a la vez. Los textos se generan con ReportLab y se superponen con `multistamp`.

1. Pulse **Cabeceras y pies**.
2. Seleccione el PDF y escriba los textos que necesite.
3. Use estos marcadores en cualquiera de los dos campos:
   - `{page}`: número real de la página.
   - `{total}`: total de páginas del documento.
   - `{date}`: fecha actual en formato `DD/MM/YYYY`.
   - `{filename}`: nombre del archivo de origen, incluida su extensión.
4. Configure el intervalo, la alineación horizontal, el tamaño, el margen y el color.
5. Revise el destino y pulse **Aplicar**.

Ejemplo de cabecera: `{filename} — {date}`. Ejemplo de pie: `Página {page} de {total}`.

- Destino predeterminado: `nombre_cabeceras_pies.pdf`.
- Debe escribir al menos una cabecera o un pie.
- Las páginas fuera del intervalo no reciben textos.
- Esta primera versión rechaza las páginas rotadas; puede normalizarlas antes con **Orientación de páginas**.
- El PDF auxiliar se elimina al terminar, incluso si PDFtk falla.

## 6. Acerca de

El botón **Acerca de** muestra la versión, el autor original y la información de la migración. Los créditos se desplazan automáticamente. Pulse **Cerrar**, **Intro** o **Escape** para salir del diálogo.

## 7. Solución de problemas

### Aparece «No se encuentra el programa 'pdftk'»

Instale PDFtk y compruebe que el ejecutable está en el `PATH`:

```bash
sudo apt install pdftk-java
command -v pdftk
```

### Python indica que falta Tkinter

Instale el módulo gráfico:

```bash
sudo apt install python3-tk
```

### La numeración, las cabeceras o los pies indican que falta ReportLab

Instale ReportLab y la fuente DejaVu:

```bash
sudo apt install python3-reportlab fonts-dejavu-core
```

### PDFtk devuelve un error

Lea el detalle del diálogo. Las causas habituales son:

- El PDF de origen está dañado o cifrado.
- Falta la contraseña del documento.
- El intervalo de páginas no existe.
- El directorio de destino no existe o no tiene permisos de escritura.
- El archivo de destino está abierto por otra aplicación.

Corrija la causa y vuelva a pulsar la operación. No se mostrará un mensaje de éxito si el proceso falla.

### El archivo de destino no cambia al usar el selector

Seleccione un archivo en el diálogo y pulse **Abrir** o **Guardar**. El campo se actualiza al confirmar el selector; también puede escribir la ruta directamente.

### La marca de agua no se ve

Compruebe el tamaño de página, la transparencia y el contenido del PDF utilizado como marca. Recuerde que la aplicación la coloca como fondo.

## 8. Desinstalación

```bash
sudo apt remove gpdftk
```

La desinstalación elimina la aplicación, pero no borra los PDF que haya creado. Para eliminar también los ficheros de configuración del sistema que pudiera dejar el paquete:

```bash
sudo apt purge gpdftk
```

## 9. Licencia y créditos

gpdftk se distribuye bajo **GNU GPL versión 3 o posterior**. Puede consultar el texto en el archivo `LICENSE` del proyecto.

- Aplicación Gambas original: Esteban M. Navas Martín.
- Versión Python/Tkinter: colaboradores de gpdftk.
- Motor PDF: PDFtk.
