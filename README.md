# Final Fantasy X · Cámara detrás del personaje (estilo FFXII)

Parche `.pnach` para **PCSX2** que pone la cámara a la espalda del personaje que manejas mientras exploras,
como en Final Fantasy XII. El stick derecho la gira y la sube o baja, R3 la vuelve a poner detrás y, si corres sin tocarla,
se coloca sola a tu espalda. En diálogos, escenas y combates
el juego usa su cámara de siempre.

**Lo hizo Claude (Anthropic) y se regala gratis.** Claude buscó en el código del juego dónde se calcula la
cámara, escribió el parche en ensamblador MIPS de PS2 y lo probó en el emulador. La idea y la prueba final
jugando son de la persona que lo pidió, dueña de este repositorio. Codex (OpenAI) ayudó en las primeras
mediciones.

![Versión 4: cámara más lejos y más ágil](capturas/camara-v4.png)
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

## Qué hace (versión 4)

- Cámara a unas 85 unidades detrás y algo por encima del personaje, mirando a la altura del pecho.
- **Stick derecho, izquierda/derecha:** gira la cámara alrededor del personaje, con arranque y frenada suaves.
- **Stick derecho, arriba/abajo:** sube o baja la cámara (stick arriba = la cámara sube). No baja del suelo.
- **R3 (pulsar el stick derecho):** vuelve a poner la cámara detrás del personaje.
- **Al correr sin tocar la cámara:** a los ~0,75 s se va colocando sola a tu espalda, poco a poco.
- **Stick izquierdo:** «arriba» avanza hacia donde mira la cámara (el propio juego ya mueve al personaje según
  la cámara que se ve).
- Al entrar en un mapa nuevo o al acabar una escena, se vuelve a colocar a la espalda.
- Solo actúa cuando la cámara del mapa está siguiendo al personaje (control libre). En diálogos y escenas,
  y en combates, se ve la cámara original.

## Limitaciones conocidas

- La cámara no comprueba paredes: en pasillos estrechos puede atravesarlas.
- FFX fija la dirección de la carrera mientras mantienes el stick izquierdo. Por eso, si giras la cámara
  corriendo, el personaje sigue recto en vez de girar «como un volante» (como en FFXII). Hay un intento
  experimental en el generador (`CAM_MANDO=1`), pero hace girar de más y viene apagado.
- Probado en Zanarkand (inicio del juego). Si encuentras un sitio donde falle, abre una *issue* con el
  mapa y qué pasa.

## Ajustarlo a tu gusto

El parche se genera con Python 3 (sin dependencias):

```bash
cd herramientas
CAM_DIST=70 CAM_GIRO_SIGNO=-1 python3 camara_pnach.py > ../SCES-50494_941BB7DE.pnach
```

| Variable | Por defecto | Qué cambia |
|---|---|---|
| `CAM_DIST` | 85 | Distancia detrás del personaje |
| `CAM_ALTO` | -38 | Altura inicial de la cámara (negativo = más arriba) |
| `CAM_MIRA` | -17 | Altura del punto al que mira |
| `CAM_ADEL` | 10 | Cuánto por delante del personaje mira |
| `CAM_GIRO` | 0.075 | Velocidad de giro con el stick derecho |
| `CAM_GIRO_SIGNO` | 1 | Pon `-1` para invertir el giro |
| `CAM_ALT_VEL` | 3 | Velocidad al subir y bajar |
| `CAM_ALT_SIGNO` | -1 | Pon `1` para invertir arriba/abajo |
| `CAM_INERCIA` | 0.40 | Suavidad con la que el giro arranca y frena (0..1) |
| `CAM_SEGUIR` | 0.50 | Rapidez con la que la cámara sigue al personaje (1 = rígida) |
| `CAM_AUTO` | 0.035 | Rapidez con la que se pone a la espalda al correr (0 = nunca) |
| `CAM_ESPERA` | 45 | Fotogramas que espera tras girarla a mano antes de recolocarse |

Cómo funciona por dentro: [docs/COMO_FUNCIONA.md](docs/COMO_FUNCIONA.md).

---

### English (short)

PCSX2 `.pnach` cheat for **Final Fantasy X PAL Spain (SCES-50494, CRC 941BB7DE)** that adds an FFXII-style
over-the-shoulder camera during field exploration. The right stick orbits and raises/lowers the camera,
R3 recentres it, and it swings behind you on its own when you run without touching it. Dialogues, cutscenes
and battles keep the original camera. Copy the `.pnach` into PCSX2's `cheats` folder and enable it in the
game's Properties → Cheats. Made by Claude (Anthropic) and given away for free. MIT licence.

Final Fantasy X es una marca de Square Enix. Este proyecto no está afiliado a Square Enix ni contiene
ningún archivo del juego.
