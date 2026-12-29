# Parche de Brave Story: New Traveler en español

Aquí solo está el parche. La ISO del juego no se incluye ni se comparte: cada quien usa su propia copia.

1. Ten tu ISO de **Brave Story - New Traveler (Undub) (ULUS-10279, textos en inglés y voces en japonés)**.
2. Aplica `Brave_Story_ES.xdelta` con [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) o xdeltaUI. En Linux:
   ```bash
   xdelta3 -d -s "tu_juego.iso" Brave_Story_ES.xdelta Brave_Story_ES.iso
   ```
3. Abre la ISO nueva en PPSSPP, o cópiala a la carpeta `ISO` de una PSP con custom firmware.

Si el programa dice que el archivo no corresponde, tu ISO es distinta de la que usé. Para compararla:

| | Tamaño | SHA-1 |
|---|---|---|
| ISO de partida | 167473152 bytes | `225e35bcb37c9d06ad839c6caffda5c63685f0e9` |
| ISO en español | | `6adabeedc0a769445507a40489925801046184d4` |

## Rehacer el parche

Después de cambiar textos y crear la ISO:

```bash
xdelta3 -e -f -9 -S none -A= -B 1500000000 -s "juego_og/Brave Story - New Traveler (Undub).iso" salida/Brave_Story_ES.iso parche/Brave_Story_ES.xdelta
```
