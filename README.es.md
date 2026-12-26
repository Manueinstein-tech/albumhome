# AlbumHome

**Trae tus fotos de Google a tu computadora, con sus fechas, lugares y álbumes. Y entérate si falta alguna.**

**[Descargar para Windows](https://github.com/Manueinstein-tech/albumhome/releases/latest/download/AlbumHome.exe)** · [Página y video](https://manueinstein-tech.github.io/albumhome/) · [English](README.md)

[![Tus álbumes en la galería sin internet](docs/media/how-es.jpg)](https://manueinstein-tech.github.io/albumhome/#uso)

AlbumHome lee los archivos ZIP de [Google Takeout](https://takeout.google.com) y arma una copia ordenada en tu disco.

> **Versión inicial (0.1).** Se probó en Windows con una descarga real de 950 fotos. Guarda una segunda copia antes de borrar algo en Google.

## Qué obtienes

- Cada foto una sola vez, por año y mes, y también dentro de sus álbumes. En discos NTFS, APFS y ext4 los álbumes no ocupan más espacio.
- La fecha y el lugar escritos dentro de tus JPEG, sin tocar la imagen.
- Un informe de lo que falta: partes del ZIP, archivos dañados y fotos que Google nombra pero no entregó, álbum por álbum.
- Una galería sin internet que se abre con doble clic: fechas, álbumes, personas, favoritas y buscador.
- Una revisión que puedes hacer años después para encontrar fotos dañadas o perdidas.

Tus fotos no salen de tu computadora, y los archivos de Google solo se leen.

## Cómo pedir tus fotos a Google

1. Entra a [takeout.google.com](https://takeout.google.com) y pulsa **Desmarcar todo**.
2. Marca solo **Google Fotos**.
3. Pulsa **Siguiente paso**, elige **.zip** y pulsa **Crear exportación**.
4. Cuando llegue el correo, descarga **todos** los archivos en tu carpeta de Descargas. No hace falta abrirlos.

## Cómo se usa

En Windows, abre `AlbumHome.exe`. No está firmado, así que Windows puede avisarte: pulsa **Más información** y **Ejecutar de todas formas**. Su SHA-256 está al lado, en [Releases](https://github.com/Manueinstein-tech/albumhome/releases).

Desde el código, en Windows, macOS o Linux: `pip install -r requirements.txt` y luego `python app.py`. Necesita Python 3.11 o superior.

La app busca la descarga sola. Revisa lo que trae, escribe cuántos ZIP te dio Google y pulsa **Copiar mis fotos**.

## Antes de borrar algo en Google

Aunque el resultado salga en verde, abre varias fotos y guarda una segunda copia en otro disco. AlbumHome compara tu copia con lo que Google puso en la descarga; no puede ver tu cuenta.

## Lo que no hace

- Los PNG, HEIC y videos reciben la fecha correcta en el archivo, pero no se escribe nada dentro. Lo mismo pasa con los JPEG que guardan datos privados de la cámara.
- No conserva el orden manual de los álbumes, los comentarios ni los "me gusta".

Licencia MIT. Sin relación con Google.
