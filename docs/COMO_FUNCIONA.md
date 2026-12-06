# Cómo funciona el parche

Todas las direcciones son de la RAM del EE (PS2) con **SCES-50494 / CRC 941BB7DE**.

## Dónde se engancha

- En el bucle del mapa, `0x0011B380` hace `jal 0x001A5A10`. Esa función calcula cada fotograma la cámara
  que se pinta. El gestor de cámara (puntero en `0x00317120`) tiene bancos de `0x620` bytes:
  - **banco 1 = posición del ojo:** `0x314EA0`, `0x314EB0`, `0x314EE0`, `0x315100`
  - **banco 0 = punto al que mira:** `0x314880`, `0x314890`, `0x3148C0`, `0x314AE0`
- El parche cambia ese `jal` por uno a su propio código (`0x000FE000`). Ese código llama primero a la
  función original y después sobrescribe los dos bancos.
- El hueco `0x00095064–0x000FFFFF` está siempre a cero y fuera del ejecutable: código en `0x000FE000`,
  variables en `0x000FF800`.

## Datos del juego que usa

| Dirección | Qué es |
|---|---|
| `0x0030BDD0` | Puntero a la ficha del personaje controlado |
| ficha + `0x558` | Posición (x, y, z); Y negativa = arriba |
| ficha + `0x578` | Ángulo hacia donde mira; dirección = (cos, sin) en (x, z) |
| `0x0057F650` | Actor al que sigue la cámara del mapa; **0 en diálogos y escenas** → el parche no actúa |
| `0x003038FC` | Sticks ya leídos: RX, RY, LX, LY (bytes, 0x80 = centro) |
| `0x003038F4` | Botones ya leídos (1 = pulsado); R3 = `0x400` |
| `0x002ED040` / `0x002E8280` / `0x002E7B30` / `0x002EC448` | float→double, sin, cos, double→float del juego |

## Cada fotograma

1. Llama a la cámara original.
2. Si `0x0057F650` es 0 (o no hay personaje), no toca nada y marca que al volver hay que recolocarse.
3. Si cambió el personaje o es la primera vez, coloca la cámara a su espalda según su ángulo.
4. Stick derecho (zona muerta 24, respuesta progresiva) con inercia: gira la dirección y cambia la altura,
   que se limita para no pasar de casi cenital ni meterse bajo el suelo.
5. R3: gira la dirección hacia la espalda del personaje hasta alinearse.
6. Si no se ha girado a mano en 45 fotogramas y el stick izquierdo está empujado, la dirección se acerca
   poco a poco a la espalda.
7. La distancia total al punto de mira es fija: al subir la cámara se acerca en horizontal (como una esfera).
8. Ojo y objetivo se suavizan hacia su sitio (`CAM_SEGUIR`) y se escriben en los cuatro campos de cada banco.

No hace falta tocar los controles: el juego calcula el movimiento a partir de la cámara que se pinta, así que
«arriba» ya avanza hacia donde mira la cámara nueva. El generador tiene un segundo gancho opcional
(`CAM_MANDO=1`, en `0x00116184`) que gira el stick izquierdo. Está desactivado porque, con el gancho
activado, el giro se aplicaría dos veces.

Lo que sí hace el juego es fijar la dirección de la carrera mientras se mantiene el stick izquierdo (y volver a
fijarla cuando el stick cambia bastante de dirección). Con `CAM_MANDO=1` el gancho gira el stick lo que ha
girado la cámara desde que se empujó, pero el personaje gira casi el doble: el juego vuelve a fijar la
dirección por su cuenta. Queda abierto.

## Herramientas

| Archivo | Para qué |
|---|---|
| `camara_pnach.py` | Genera el `.pnach` |
| `asm_ee.py` | Mini ensamblador R5900 (solo las instrucciones que se usan) |
| `mips_ee.py` | Mini desensamblador para leer `eeMemory.bin` de un estado `.p2s` (Python 3.14+ por el ZIP zstd) |
| `pine.py` | Cliente PINE de PCSX2 (activar `EnablePINE = true`) para leer y escribir la RAM en directo |
| `prueba_mando.py`, `prueba_giro.py`, `prueba_alto.py`, `prueba_auto.py`, `pulsar.py` | Mueven al personaje escribiendo en los búferes DMA del mando, para probar sin tocar el mando |

Aviso: escribir **código** por PINE con el juego en marcha puede colgar PCSX2. El código va siempre en el `.pnach`.
