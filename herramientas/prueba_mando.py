#!/usr/bin/env python3
"""Mueve a Tidus escribiendo el stick izquierdo en el búfer del mando (0x78AE80/0x78AF40) por PINE.
Autor: Claude (Anthropic) · 2026-12-05. Uso: prueba_mando.py LX LY segundos [LX LY segundos ...]  (0x80 = centro)"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pine import Pine
BUF = (0x78AE80, 0x78AEC0, 0x78AF40)
p = Pine(); b = p.r32(0x30BDD0)
def info(t):
    x, y, z = p.rf(b + 0x558, 3); a = p.rf(b + 0x578); dx, dz = p.rf(0xFF800, 2)
    print(f"{t:8s} pos=({x:8.2f},{y:7.2f},{z:8.2f}) ang={a:6.2f} cam_dir=({dx:5.2f},{dz:5.2f})")
info("inicio")
a = sys.argv[1:]
for i in range(0, len(a), 3):
    lx, ly, s = int(a[i], 0), int(a[i+1], 0), float(a[i+2])
    t = time.time()
    while time.time() - t < s:
        for q in BUF:
            p.w8(q + 6, lx); p.w8(q + 7, ly)
    info(f"{lx:02X},{ly:02X}")
for q in BUF:
    p.w8(q + 6, 0x80); p.w8(q + 7, 0x80)
