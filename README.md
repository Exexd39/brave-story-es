# Brave Story: New Traveler en español (PSP)

Traducción de fans del inglés al español (voces en japonés), hecha con ayuda de IA.

## Jugar

El parche y los pasos están en [`parche/`](parche/LEEME.md). Hace falta tu propia ISO del juego: aquí no hay ninguna.
¿Encontraste un error? Abre un *issue* con una captura.

## Cambiar la traducción

La ISO y los archivos del juego no están aquí. Con la ISO «Undub» (textos en inglés, voces en japonés) en `juego_og/`:

```bash
python3 herramientas/prepara.py      # una sola vez: saca del juego lo necesario
python3 herramientas/construye.py    # arma salida/Brave_Story_ES.iso
```

Hace falta Linux con `7z`, `python3`, `numpy` y `Pillow`.

## Abrir el editor

```bash
herramientas/editor/abrir.sh
```

Se abre en el navegador (`http://127.0.0.1:7708/`), pero todo funciona en este PC, sin internet. Para cerrarlo,
Ctrl+C en la terminal. La primera pantalla explica qué se puede tocar y qué no.

- **Sin spoilers**: difumina los textos hasta que abres uno. Viene activado.
- **Guardar**: Ctrl+Enter guarda y pasa al siguiente, Ctrl+S guarda, Esc cancela.
- **Avisos**: textos que no caben o tienen algo raro. Si algo rompería el juego, no deja guardarlo.
- **Deshacer**: quita el último guardado, y se puede repetir.
- **Crear ISO** y **Probar**: arma `salida/Brave_Story_ES.iso` y la abre en PPSSPP.

## Archivos

- `texto/`: todo lo que se traduce. `d*.txt` diálogos, `tablas*.txt` objetos, artes y monstruos, `boot.txt` menús,
  `escenas.txt` subtítulos, `mapas.json` zonas y personajes, `capitulos.txt` portadas, `letreros.txt` letreros de combate.
- `herramientas/construye.py`: arma la ISO. `herramientas/verifica.py`: la relee y compara los textos con `texto/`.
- `juego_og/`: ISO original, no se modifica. `trabajo/`: archivos sacados del juego. `salida/`: ISO en español.

## En una PSP física

Copiar `salida/Brave_Story_ES.iso` a la carpeta `ISO` de la tarjeta. Hace falta custom firmware (el programa del
juego va sin cifrar).
