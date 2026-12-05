# Final Fantasy X · Cámara detrás del personaje (estilo FFXII)

Parche `.pnach` para **PCSX2** que pone la cámara a la espalda del personaje que manejas mientras exploras,
como en Final Fantasy XII. El stick derecho la gira alrededor del personaje. En diálogos, escenas y combates
el juego usa su cámara de siempre.

**Lo hizo Claude (Anthropic) y se regala gratis.** Claude buscó en el código del juego dónde se calcula la
cámara, escribió el parche en ensamblador MIPS de PS2 y lo probó en el emulador. La idea y la prueba final
jugando son de la persona que lo pidió, dueña de este repositorio. Codex (OpenAI) ayudó en las primeras
mediciones.

![Cámara girada con el stick derecho](capturas/puente-camara-girada.png)
![Caminando por el puente de Zanarkand](capturas/puente-caminando.png)

## Qué versión del juego

| | |
|---|---|
| Juego | Final Fantasy X (PAL, España) |
| Serial | SCES-50494 |
| CRC (PCSX2) | 941BB7DE |
| Emulador probado | PCSX2 v2.8.2 (macOS) |

Con otra versión (NTSC, PAL de otro país, International, HD Remaster) **no funciona**: las direcciones cambian.

## Instalación

1. Copia `SCES-50494_941BB7DE.pnach` en la carpeta `cheats` de PCSX2:
   - macOS: `~/Library/Application Support/PCSX2/cheats/`
   - Windows: `Documentos\PCSX2\cheats\`
   - Linux: `~/.config/PCSX2/cheats/`
2. En PCSX2: clic derecho en el juego → **Propiedades** → **Trucos**. Activa «Camara detras del personaje»
   (y, si hace falta, «Activar trucos»).
3. Juega. Para quitarlo, desmárcalo en el mismo sitio.

No modifica el disco ni tus partidas: solo cambia la memoria mientras el juego corre.

## Qué hace

- Cámara 62 unidades detrás y 30 por encima del personaje, mirando a la altura del pecho.
- **Stick derecho:** gira la cámara. **Stick izquierdo:** «arriba» siempre avanza hacia donde mira la cámara
  (el propio juego ya mueve al personaje según la cámara que se ve).
- No gira sola: se queda donde la dejas, como en FFXII. Al entrar en un mapa nuevo o al acabar una escena,
  se vuelve a colocar a la espalda.
- Solo actúa cuando la cámara del mapa está siguiendo al personaje (control libre). En diálogos y escenas,
  y en combates, se ve la cámara original.

## Limitaciones conocidas

- La cámara no comprueba paredes: en pasillos estrechos puede atravesarlas.
- Probado en Zanarkand (inicio del juego). Si encuentras un sitio donde falle, abre una *issue* con el
  mapa y qué pasa.

## Ajustarlo a tu gusto

El parche se genera con Python 3 (sin dependencias):

```bash
cd herramientas
CAM_DIST=70 CAM_ALTO=-35 CAM_GIRO_SIGNO=-1 python3 camara_pnach.py > ../SCES-50494_941BB7DE.pnach
```

| Variable | Por defecto | Qué cambia |
|---|---|---|
| `CAM_DIST` | 62 | Distancia detrás del personaje |
| `CAM_ALTO` | -30 | Altura de la cámara (negativo = más arriba) |
| `CAM_MIRA` | -16 | Altura del punto al que mira |
| `CAM_ADEL` | 10 | Cuánto por delante del personaje mira |
| `CAM_GIRO` | 0.045 | Velocidad de giro con el stick derecho |
| `CAM_GIRO_SIGNO` | 1 | Pon `-1` para invertir el giro |
| `CAM_SUAVE` | 0 | Si es mayor que 0, la cámara se va colocando sola a la espalda |

Cómo funciona por dentro: [docs/COMO_FUNCIONA.md](docs/COMO_FUNCIONA.md).

---

### English (short)

PCSX2 `.pnach` cheat for **Final Fantasy X PAL Spain (SCES-50494, CRC 941BB7DE)** that adds an FFXII-style
over-the-shoulder camera during field exploration. The right stick orbits the camera. Dialogues, cutscenes
and battles keep the original camera. Copy the `.pnach` into PCSX2's `cheats` folder and enable it in the
game's Properties → Cheats. Made by Claude (Anthropic) and given away for free. MIT licence.

Final Fantasy X es una marca de Square Enix. Este proyecto no está afiliado a Square Enix ni contiene
ningún archivo del juego.
