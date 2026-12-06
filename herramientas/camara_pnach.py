#!/usr/bin/env python3
"""Genera el parche de cámara en tercera persona para FFX PAL España (SCES-50494, CRC 941BB7DE).

Autor: Claude (Anthropic) · 2026-12-05 · Proyecto FFX cámara en tercera persona (PCSX2 v2.8.2)
v4b: R3 recentra; al correr sin tocar la cámara se pone sola a la espalda (salvo si corre hacia ella).
v4: más lejos (radio ~97), giro más rápido con respuesta progresiva, menos inercia y seguimiento más ágil.
v3: stick derecho también arriba/abajo, giros con inercia y seguimiento suave.
v1: cámara detrás del personaje. v2: giro con el stick derecho, sin auto-giro (estilo FFXII), se recoloca
al cambiar de mapa o al acabar una escena, y no actúa si la cámara del mapa no sigue a nadie (0x0057F650 = 0).

Cómo funciona (resumen; detalle en NOTAS.md):
- Gancho A (cámara): en el bucle del mapa, 0x0011B380 hace `jal 0x001A5A10` (cámara final del motor:
  banco 1 = ojo, banco 0 = punto al que mira). Lo cambiamos por `jal CAMARA`. CAMARA llama a la original,
  apunta hacia dónde miraba la cámara original y luego pone la suya detrás del personaje.
- Gancho B (mando): 0x00116184 hace `jal 0x00119A10` justo después de que el juego copie los sticks en
  0x003038FC (RX, RY, LX, LY). Lo cambiamos por `jal MANDO`, que gira el stick izquierdo el ángulo entre
  la cámara original y la nuestra (así "arriba" = alejarse de NUESTRA cámara) y salta a 0x00119A10.
  Solo gira si en el fotograma anterior la cámara estuvo activa (bandera VARS+0x28); en combate no.
- Código en 0x000FE000-0x000FF7FF y variables en 0x000FF800 (zona siempre vacía, fuera del ejecutable).

Uso: python3 -I camara_pnach.py > ../parches/SCES-50494_941BB7DE.pnach
Ajustes por variables de entorno CAM_* (ver abajo).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm_ee import *  # noqa: E402,F403

CUEVA = 0x000FE000         # gancho A
CUEVA_MANDO = 0x000FEC00   # gancho B
VARS = 0x000FF800
SITIO = 0x0011B380         # jal 0x001A5A10
SITIO_MANDO = 0x00116184   # jal 0x00119A10
F_CAM = 0x001A5A10
F_MANDO = 0x00119A10
F_F2D, F_SIN, F_COS, F_D2F = 0x002ED040, 0x002E8280, 0x002E7B30, 0x002EC448
PTR_ACTOR = 0x0030BDD0
SEGUIDO = 0x0057F650       # actor que sigue la cámara del mapa; 0 en diálogos/escenas (control libre si != 0)
STICKS = 0x003038FC        # RX, RY, LX, LY (bytes, 0x80 = centro)
OJO = (0x00314EA0, 0x00314EB0, 0x00314EE0, 0x00315100)      # banco 1
OBJ = (0x00314880, 0x00314890, 0x003148C0, 0x00314AE0)      # banco 0

E = os.environ.get
DIST = float(E("CAM_DIST", 85.0))      # distancia horizontal detrás
ALTO = float(E("CAM_ALTO", -38.0))     # altura del ojo respecto a los pies (Y negativa = arriba)
MIRA_ALTO = float(E("CAM_MIRA", -17.0))
MIRA_ADEL = float(E("CAM_ADEL", 10.0))
SUAVE = float(E("CAM_SUAVE", 0.0))     # 0 = como FFXII (no se recoloca sola); >0 se va poniendo a la espalda
GIRO = float(E("CAM_GIRO", 0.075)) / 128.0   # radianes por fotograma con el stick derecho a tope
GIRO_SIGNO = float(E("CAM_GIRO_SIGNO", 1.0))
ZONA_MUERTA = float(E("CAM_ZM", 24.0))
# v3: arriba/abajo con el stick derecho, giros con inercia y cámara que sigue con suavidad
ALT_VEL = float(E("CAM_ALT_VEL", 3.0)) / 128.0  # unidades de altura por fotograma con el stick a tope
ALT_SIGNO = float(E("CAM_ALT_SIGNO", -1.0))      # -1 (elegido por Alex): stick arriba = cámara sube; 1: stick arriba = cámara baja
INERCIA = float(E("CAM_INERCIA", 0.40))          # 0..1: rapidez con la que el giro arranca y frena
SEGUIR = float(E("CAM_SEGUIR", 0.50))           # 0..1: rapidez con la que la cámara alcanza su sitio (1 = rígida)
AUTO = float(E("CAM_AUTO", 0.035))              # al correr sin tocar la cámara, rapidez con que se pone a la espalda
ESPERA = int(E("CAM_ESPERA", 45))                # fotogramas de espera tras girarla a mano antes de recolocarse
BOTONES = 0x003038F4       # botones procesados (1 = pulsado); R3 = 0x400
BIT_R3 = 0x0400
RADIO = ((DIST + MIRA_ADEL) ** 2 + (ALTO - MIRA_ALTO) ** 2) ** 0.5
H0 = ALTO - MIRA_ALTO                 # altura inicial del ojo sobre el punto de mira (-14 = un poco por encima)
H_MIN = -0.78 * RADIO                  # lo más alta: casi desde arriba
H_MAX = -MIRA_ALTO - 8.0               # lo más baja: el ojo queda unas 8 u sobre los pies (no se mete bajo el suelo)
SIGNO_MANDO = int(E("CAM_MANDO_SIGNO", 1))   # sentido del giro del stick izquierdo (se fija probando)
MANDO = int(E("CAM_MANDO", 0))   # 1 = gancho B. NO hace falta: el juego ya mueve al personaje según la cámara que se pinta

# variables (desplazamientos sobre VARS)
V_DX, V_DZ, V_INI = 0x00, 0x04, 0x08
V_COS, V_SIN = 0x10, 0x14
V_OX, V_OZ = 0x20, 0x24
V_ACTIVA, V_ULT = 0x28, 0x2C
V_H, V_VG, V_VA = 0x30, 0x34, 0x38      # altura del ojo sobre el punto de mira, velocidad de giro, velocidad vertical
V_D0X, V_D0Z, V_HELD = 0x60, 0x64, 0x68   # cámara al empezar a empujar el stick izquierdo; stick empujado
V_T, V_REC = 0x58, 0x5C                 # fotogramas desde el último giro manual; R3 pulsado (recentrando)
V_CAM = 0x40                            # ojo (x,y,z) y objetivo (x,y,z) suavizados: 0x40..0x54


def s16(x):
    return x - 0x10000 if x & 0x8000 else x


VH, VL = hi_lo(VARS)
VL = s16(VL)


def cf(P, freg, valor):
    """Carga una constante float en $f<freg> usando at."""
    b = fbits(valor)
    P(lui('at', b >> 16))
    if b & 0xFFFF:
        P(ori('at', 'at', b & 0xFFFF))
    P(mtc1('at', freg))


def trig(P, fun, freg_in, var_off):
    """fun(ángulo) con las funciones del juego (doble precisión) -> float en VARS+var_off."""
    P(mov_s(12, freg_in), jal(F_F2D), NOP, daddu('a0', 'v0', 'zero'),
      jal(fun), NOP, daddu('a0', 'v0', 'zero'), jal(F_D2F), NOP,
      lui('s1', VH), swc1(0, VL + var_off, 's1'))


def normaliza(P, fx, fz, etiqueta):
    """Normaliza (fx, fz) en sitio si su longitud no es casi cero. Usa f9-f11."""
    P(mul_s(10, fx, fx), mul_s(11, fz, fz), add_s(10, 10, 11), sqrt_s(10, 10))
    cf(P, 11, 0.0001)
    P(c_lt_s(10, 11))
    P.br(bc1t, to=etiqueta)
    P(NOP, div_s(fx, fx, 10), div_s(fz, fz, 10))
    P.label(etiqueta)


def construir_camara():
    P = Prog(CUEVA)
    P(addiu('sp', 'sp', -0x40), sd('ra', 0x00, 'sp'), sd('s0', 0x10, 'sp'), sd('s1', 0x20, 'sp'),
      swc1(20, 0x30, 'sp'), jal(F_CAM), NOP)
    # dirección de la cámara original (objetivo - ojo) en el plano, guardada para el gancho del mando
    P(lui('t0', 0x31), lui('s1', VH),
      lwc1(0, OJO[0] - 0x310000, 't0'), lwc1(1, OJO[0] - 0x310000 + 8, 't0'),
      lwc1(2, OBJ[0] - 0x310000, 't0'), lwc1(3, OBJ[0] - 0x310000 + 8, 't0'),
      sub_s(2, 2, 0), sub_s(3, 3, 1))
    normaliza(P, 2, 3, 'o_ok')
    P(swc1(2, VL + V_OX, 's1'), swc1(3, VL + V_OZ, 's1'))
    # ¿control libre? si la cámara del mapa no sigue a nadie (diálogo, escena) no tocamos nada
    P(lui('t0', hi_lo(SEGUIDO)[0]), lw('t1', s16(hi_lo(SEGUIDO)[1]), 't0'))
    P.br(beq, 't1', 'zero', to='inactiva')
    P(NOP)
    # actor
    P(lui('t0', hi_lo(PTR_ACTOR)[0]), lw('s0', s16(hi_lo(PTR_ACTOR)[1]), 't0'))
    P.br(beq, 's0', 'zero', to='inactiva')
    P(NOP)
    # si cambia el actor (mapa nuevo) se vuelve a colocar detrás
    P(lw('t1', VL + V_ULT, 's1'))
    P.br(beq, 't1', 's0', to='mismo')
    P(NOP, sw('zero', VL + V_INI, 's1'), sw('s0', VL + V_ULT, 's1'))
    P.label('mismo')
    # ángulo -> cos/sin
    P(lwc1(20, 0x578, 's0'))
    trig(P, F_COS, 20, V_COS)
    trig(P, F_SIN, 20, V_SIN)
    P(lui('s1', VH), lwc1(4, VL + V_COS, 's1'), lwc1(5, VL + V_SIN, 's1'))
    # inicialización: detrás de hacia donde mira, altura por defecto, sin velocidad y sin suavizado
    P(lw('t1', VL + V_INI, 's1'))
    P.br(bne, 't1', 'zero', to='ya_ini')
    P(NOP, swc1(4, VL + V_DX, 's1'), swc1(5, VL + V_DZ, 's1'))
    cf(P, 8, H0)
    P(swc1(8, VL + V_H, 's1'), sw('zero', VL + V_VG, 's1'), sw('zero', VL + V_VA, 's1'),
      addiu('t1', 'zero', 1), sw('t1', VL + V_INI, 's1'))
    P.label('ya_ini')
    P(lwc1(6, VL + V_DX, 's1'), lwc1(7, VL + V_DZ, 's1'))
    sx, sl = hi_lo(STICKS)

    def eje(byte, escala, var, etq):
        """f8 = velocidad suavizada del eje (stick con zona muerta * escala, con inercia). Guarda en var."""
        P(lui('t2', sx), lbu('t1', s16(sl) + byte, 't2'), mtc1('t1', 8), cvt_s_w(8, 8))
        cf(P, 9, 128.0)
        P(sub_s(8, 8, 9), abs_s(9, 8))
        cf(P, 10, ZONA_MUERTA)
        P(c_lt_s(9, 10))
        P.br(bc1f, to=etq)
        P(NOP)
        cf(P, 8, 0.0)
        P.br(beq, 'zero', 'zero', to=etq + '_ok')
        P(NOP)
        P.label(etq)
        # respuesta progresiva: empieza en 0 al salir de la zona muerta y llega a 128 a tope
        P(sub_s(11, 9, 10), div_s(11, 11, 9), mul_s(8, 8, 11))
        cf(P, 11, 128.0 / (128.0 - ZONA_MUERTA))
        P(mul_s(8, 8, 11))
        P.label(etq + '_ok')
        cf(P, 9, escala)
        P(mul_s(8, 8, 9), lwc1(9, VL + var, 's1'), sub_s(8, 8, 9))
        cf(P, 10, INERCIA)
        P(mul_s(8, 8, 10), add_s(8, 9, 8), swc1(8, VL + var, 's1'))

    # stick derecho horizontal: girar alrededor del personaje
    eje(0, GIRO * GIRO_SIGNO, V_VG, 'zm_x')
    P(mul_s(9, 7, 8), mul_s(10, 6, 8),         # dz*a, dx*a
      sub_s(6, 6, 9), add_s(7, 7, 10))         # dx -= dz*a ; dz += dx*a
    # temporizador: si se está girando a mano, esperar ESPERA fotogramas antes de recolocar sola
    P(abs_s(9, 8))
    cf(P, 10, 0.0005)
    P(c_lt_s(9, 10))
    P.br(bc1t, to='quieto')
    P(NOP, addiu('t1', 'zero', ESPERA), sw('t1', VL + V_T, 's1'), sw('zero', VL + V_REC, 's1'))
    P.br(beq, 'zero', 'zero', to='tras_t')
    P(NOP)
    P.label('quieto')
    P(lw('t1', VL + V_T, 's1'))
    P.br(blez, 't1', to='tras_t')
    P(NOP, addiu('t1', 't1', -1), sw('t1', VL + V_T, 's1'))
    P.label('tras_t')
    # R3: recentrar detrás del personaje
    bh, bl = hi_lo(BOTONES)
    P(lui('t2', bh), lw('t1', s16(bl), 't2'), andi('t1', 't1', BIT_R3))
    P.br(beq, 't1', 'zero', to='sin_r3')
    P(NOP, addiu('t1', 'zero', 1), sw('t1', VL + V_REC, 's1'))
    P.label('sin_r3')
    P(mul_s(9, 4, 6), mul_s(10, 5, 7), add_s(9, 9, 10))          # f9 = dot(mirada, cámara)
    P(lw('t1', VL + V_REC, 's1'))
    P.br(beq, 't1', 'zero', to='no_rec')
    P(NOP)
    # recentrando: si va muy torcida gira a paso fijo hacia su espalda; si no, se acerca rápido
    cf(P, 10, 0.995)
    P(c_lt_s(10, 9))
    P.br(bc1f, to='rec_sigue')
    P(NOP, sw('zero', VL + V_REC, 's1'))
    P.label('rec_sigue')
    cf(P, 10, 0.5)
    P(c_lt_s(9, 10))
    P.br(bc1f, to='rec_cerca')
    P(NOP)
    P(mul_s(9, 6, 5), mul_s(10, 7, 4), sub_s(9, 9, 10))          # f9 = cruz: >0 la espalda queda a la izquierda
    cf(P, 8, 0.0)
    cf(P, 10, 0.18)
    P(c_lt_s(9, 8))
    P.br(bc1f, to='rec_signo')
    P(NOP, neg_s(10, 10))
    P.label('rec_signo')
    P(mul_s(9, 7, 10), mul_s(11, 6, 10), sub_s(6, 6, 9), add_s(7, 7, 11))
    P.br(beq, 'zero', 'zero', to='sin_auto')
    P(NOP)
    P.label('rec_cerca')
    cf(P, 11, 0.30)
    P.br(beq, 'zero', 'zero', to='aplicar')
    P(NOP)
    P.label('no_rec')
    # automático: solo si no se ha girado a mano hace poco, si el personaje se mueve
    # y si no corre hacia la cámara (así no da la vuelta de golpe)
    P(lw('t1', VL + V_T, 's1'))
    P.br(bne, 't1', 'zero', to='sin_auto')
    P(NOP)
    cf(P, 10, -0.3)
    P(c_lt_s(9, 10))
    P.br(bc1t, to='sin_auto')
    P(NOP)
    sx2, sl2 = hi_lo(STICKS)
    P(lui('t2', sx2), lbu('t1', s16(sl2) + 2, 't2'), mtc1('t1', 9), cvt_s_w(9, 9),
      lbu('t1', s16(sl2) + 3, 't2'), mtc1('t1', 10), cvt_s_w(10, 10))
    cf(P, 11, 128.0)
    P(sub_s(9, 9, 11), sub_s(10, 10, 11), abs_s(9, 9), abs_s(10, 10), add_s(9, 9, 10))
    cf(P, 10, 48.0)
    P(c_lt_s(9, 10))
    P.br(bc1t, to='sin_auto')
    P(NOP)
    cf(P, 11, AUTO)
    P.label('aplicar')
    P(sub_s(9, 4, 6), mul_s(9, 9, 11), add_s(6, 6, 9),
      sub_s(9, 5, 7), mul_s(9, 9, 11), add_s(7, 7, 9))
    P.label('sin_auto')
    normaliza(P, 6, 7, 'd_ok')
    P(swc1(6, VL + V_DX, 's1'), swc1(7, VL + V_DZ, 's1'))
    # stick derecho vertical: subir o bajar la cámara (Y negativa = arriba), con límites
    eje(1, -ALT_VEL * ALT_SIGNO, V_VA, 'zm_y')
    P(lwc1(12, VL + V_H, 's1'), add_s(12, 12, 8))
    cf(P, 9, H_MIN)
    P(max_s(12, 12, 9))
    cf(P, 9, H_MAX)
    P(min_s(12, 12, 9), swc1(12, VL + V_H, 's1'))
    # distancia horizontal para mantener el radio: sqrt(R^2 - h^2)
    cf(P, 9, RADIO * RADIO)
    P(mul_s(10, 12, 12), sub_s(10, 9, 10), sqrt_s(10, 10))
    # posición del actor
    P(lwc1(0, 0x558, 's0'), lwc1(1, 0x55C, 's0'), lwc1(2, 0x560, 's0'))
    # objetivo = pos + dir*ADEL + (0, MIRA, 0)
    cf(P, 8, MIRA_ADEL)
    P(mul_s(9, 6, 8), add_s(16, 0, 9), mul_s(9, 7, 8), add_s(18, 2, 9))
    cf(P, 8, MIRA_ALTO)
    P(add_s(17, 1, 8))
    # ojo = objetivo - dir*horizontal + (0, h, 0)
    P(mul_s(9, 6, 10), sub_s(13, 16, 9), mul_s(9, 7, 10), sub_s(15, 18, 9), add_s(14, 17, 12))
    # seguimiento suave: cam += (deseado - cam) * SEGUIR; al (re)colocarse va directa
    P(lw('t1', VL + V_INI, 's1'), addiu('t2', 'zero', 1))
    P.br(beq, 't1', 't2', to='directo')       # V_INI = 1 justo tras colocarse; luego vale 2
    P(NOP)
    cf(P, 8, SEGUIR)
    for k, fr in enumerate((13, 14, 15, 16, 17, 18)):
        P(lwc1(9, VL + V_CAM + 4 * k, 's1'), sub_s(10, fr, 9), mul_s(10, 10, 8), add_s(fr, 9, 10))
    P.label('directo')
    for k, fr in enumerate((13, 14, 15, 16, 17, 18)):
        P(swc1(fr, VL + V_CAM + 4 * k, 's1'))
    P(addiu('t1', 'zero', 2), sw('t1', VL + V_INI, 's1'))
    P(lui('t0', 0x31))
    for a in OJO:
        lo = a - 0x310000
        P(swc1(13, lo, 't0'), swc1(14, lo + 4, 't0'), swc1(15, lo + 8, 't0'))
    for a in OBJ:
        lo = a - 0x310000
        P(swc1(16, lo, 't0'), swc1(17, lo + 4, 't0'), swc1(18, lo + 8, 't0'))
    P(addiu('t1', 'zero', 1), sw('t1', VL + V_ACTIVA, 's1'))
    P.br(beq, 'zero', 'zero', to='fin')
    P(NOP)
    # al salir de una escena la cámara se vuelve a colocar a la espalda
    P.label('inactiva')
    P(lui('s1', VH), sw('zero', VL + V_INI, 's1'))
    P.label('fin')
    P(ld('ra', 0x00, 'sp'), ld('s0', 0x10, 'sp'), ld('s1', 0x20, 'sp'), lwc1(20, 0x30, 'sp'),
      jr('ra'), addiu('sp', 'sp', 0x40))
    w = P.fin()
    assert CUEVA + 4 * len(w) <= CUEVA_MANDO, "el código de cámara pisa el del mando"
    return w


def construir_mando():
    """Efecto volante: el juego fija el rumbo con la cámara del momento en que empiezas a empujar el stick
    izquierdo. Mientras lo mantienes, giramos el stick lo mismo que haya girado la cámara desde entonces.
    Solo usa t7-t9, at y f0-f11."""
    P = Prog(CUEVA_MANDO)
    sx, sl = hi_lo(STICKS)
    sl = s16(sl)
    P(lui('t7', VH), lw('t8', VL + V_ACTIVA, 't7'))
    P.br(beq, 't8', 'zero', to='suelta')
    P(NOP, sw('zero', VL + V_ACTIVA, 't7'),
      lui('t9', sx), lbu('t8', sl + 2, 't9'), mtc1('t8', 0), cvt_s_w(0, 0),
      lbu('t8', sl + 3, 't9'), mtc1('t8', 1), cvt_s_w(1, 1))
    cf(P, 2, 128.0)
    P(sub_s(0, 0, 2), sub_s(1, 1, 2), abs_s(2, 0), abs_s(3, 1), add_s(2, 2, 3))
    cf(P, 3, 48.0)
    P(c_lt_s(2, 3))
    P.br(bc1t, to='suelta')
    P(NOP, lw('t8', VL + V_HELD, 't7'))
    P.br(bne, 't8', 'zero', to='girar')
    P(NOP, lw('t8', VL + V_DX, 't7'), sw('t8', VL + V_D0X, 't7'), lw('t8', VL + V_DZ, 't7'), sw('t8', VL + V_D0Z, 't7'),
      addiu('t8', 'zero', 1), sw('t8', VL + V_HELD, 't7'))
    P.br(beq, 'zero', 'zero', to='salir')
    P(NOP)
    P.label('girar')
    P(lwc1(3, VL + V_D0X, 't7'), lwc1(4, VL + V_D0Z, 't7'),
      lwc1(5, VL + V_DX, 't7'), lwc1(6, VL + V_DZ, 't7'),
      mul_s(7, 3, 5), mul_s(8, 4, 6), add_s(7, 7, 8),     # c = d0·d
      mul_s(8, 3, 6), mul_s(9, 4, 5), sub_s(8, 8, 9))     # s = d0×d
    P(mul_s(9, 7, 0), mul_s(10, 8, 1))
    P(add_s(9, 9, 10) if SIGNO_MANDO > 0 else sub_s(9, 9, 10))
    P(mul_s(10, 7, 1), mul_s(11, 8, 0))
    P(sub_s(10, 10, 11) if SIGNO_MANDO > 0 else add_s(10, 10, 11))
    cf(P, 2, 128.5)
    P(add_s(9, 9, 2), add_s(10, 10, 2))
    cf(P, 2, 0.0)
    P(max_s(9, 9, 2), max_s(10, 10, 2))
    cf(P, 2, 255.0)
    P(min_s(9, 9, 2), min_s(10, 10, 2),
      cvt_w_s(9, 9), mfc1('t8', 9), sb('t8', sl + 2, 't9'),
      cvt_w_s(10, 10), mfc1('t8', 10), sb('t8', sl + 3, 't9'))
    P.br(beq, 'zero', 'zero', to='salir')
    P(NOP)
    P.label('suelta')
    P(lui('t7', VH), sw('zero', VL + V_HELD, 't7'))
    P.label('salir')
    P(j(F_MANDO), NOP)
    return P.fin()


def pnach(nombre="Camara detras del personaje"):
    out = ["gametitle=Final Fantasy X (PAL-S) [SCES-50494]", "", f"[{nombre}]", "author=Claude (Anthropic)",
           "description=Camara en tercera persona detras del personaje (estilo FFXII). Stick derecho gira y sube/baja, R3 la centra, al correr se pone sola a la espalda.", ""]
    for base, w in ((CUEVA, construir_camara()), (CUEVA_MANDO, construir_mando() if MANDO else [])):
        for i, x in enumerate(w):
            out.append(f"patch=1,EE,{base + 4 * i:08X},word,{x:08X}")
    out.append(f"patch=1,EE,{SITIO:08X},word,{jal(CUEVA):08X}")
    if MANDO:
        out.append(f"patch=1,EE,{SITIO_MANDO:08X},word,{jal(CUEVA_MANDO):08X}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    sys.stdout.write(pnach())
