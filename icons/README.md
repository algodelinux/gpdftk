# Recursos gráficos

`gpdftk.svg` contiene el logotipo principal. `operations/` contiene los 18 iconos de las operaciones y de los botones Manual, Metadatos, Acerca de, Salir y selección de archivos.

Todos comparten una rejilla de 64×64, trazos redondeados y la paleta índigo/turquesa de la aplicación. El icono de salida utiliza la variante roja y el selector de archivos utiliza una variante turquesa.

## Regenerar los PNG

Instale `librsvg2-bin` y ejecute desde cualquier directorio:

```bash
./icons/render.sh
```

El script genera:

- `gpdftk.png` a 48×48 para la ventana de la aplicación.
- `icons/128x128/gpdftk.png` e `icons/256x256/gpdftk.png` para el escritorio.
- Los PNG de 32×32 de `imagenes/`, conservando los nombres que utiliza la interfaz.

Los SVG son las fuentes editables; los PNG generados se versionan porque la aplicación y el paquete los necesitan en tiempo de ejecución.
