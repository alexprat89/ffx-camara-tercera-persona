#!/usr/bin/env python3
"""Pulsa un botón del mando virtual por PINE (byte 2/3 del búfer DMA, a 0 = pulsado). Autor: Claude (Anthropic) · 2026-12-05
Uso: pulsar.py BOTON segundos   BOTON: x, o, cuadrado, triangulo, start, select, r1, l1, r2, l2"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pine import Pine
B = {"select": (2, 0), "start": (2, 3), "l2": (3, 0), "r2": (3, 1), "l1": (3, 2), "r1": (3, 3),
     "triangulo": (3, 4), "o": (3, 5), "x": (3, 6), "cuadrado": (3, 7)}
p = Pine(); byte, bit = B[sys.argv[1]]; s = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
t = time.time()
while time.time() - t < s:
    for q in (0x78AE80, 0x78AEC0, 0x78AF40): p.w8(q + byte, 0xFF & ~(1 << bit))
for q in (0x78AE80, 0x78AEC0, 0x78AF40): p.w8(q + 2, 0xFF); p.w8(q + 3, 0xFF)
