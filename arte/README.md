# Arte de DevPal LATAM

Archivos preparados localmente para la paleta. La edición web los incrusta en `index.html`; no se descargan al abrirla.

## Fondos

Recortes JPEG de fan art de Rias Gremory obtenidos de las URL indicadas por el propietario del proyecto:

1. `fondos/rias-1.jpg` — <https://pbs.twimg.com/media/HZt8SWWWsAA5HTt?format=jpg&name=large>
2. `fondos/rias-2.jpg` — <https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQhnqnK70gt1XQDckorr8pvyT98XGoHRu_mE_MPeINt2UTJd1k2o1Uqpys&s=10>
3. `fondos/rias-3.jpg` — <https://i.pinimg.com/736x/07/cc/d6/07ccd6f14f15d3f66ea03798b086bb9b.jpg>
4. `fondos/rias-4.jpg` — <https://pbs.twimg.com/media/HTq3-W0awAAUs5x?format=jpg&name=large>
5. `fondos/rias-5.jpg` — <https://i.pinimg.com/736x/3e/34/06/3e3406dd3ace8d738b6604de0844be12.jpg>
6. `fondos/rias-6.jpg` — <https://i.pinimg.com/736x/fe/cd/e4/fecde428da39edf06ac4daa89feaef4d.jpg>

La séptima dirección aportada era un enlace temporal `blob:` del navegador y no se pudo descargar. Las imágenes son fan art de sus autores: se incluyen como material personal y no están cubiertas por la licencia del código de la paleta. Las fuentes de cada archivo no se pudieron verificar desde las URL de CDN; antes de publicar el repositorio, confirma sus atribuciones.

## Logos e icono

`logos/logo-1.png` a `logos/logo-6.png` son los PNG de `~/Pictures/APP-LOGOS/`, redimensionados a 256 × 256 con ffmpeg. Se muestran en la cabecera y rotan como icono de ventana. En GTK, al abrir la app se elige uno de ellos para el campo `Icon=` del lanzador local; no se reescribe durante la rotación.

Los fondos se reducen a un máximo de 1100 × 800 y se recomprimen para que `index.html` pese menos y la app decodifique menos memoria. Para reemplazarlos, sustituye los archivos conservando su extensión y regenera la edición web con `python3 web/generar.py`.
