#!/usr/bin/env python3
"""Prueba controles relativos: gira la cámara con el stick derecho y avanza. Autor: Claude (Anthropic) · 2026-12-05
Uso: prueba_giro.py RX seg_giro LX LY seg_mov"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pine import Pine
p = Pine(); b = p.r32(0x30BDD0); BUF = (0x78AE80, 0x78AEC0, 0x78AF40)
def hold(rx, lx, ly, s):
    t = time.time()
    while time.time() - t < s:
        for q in BUF: p.w8(q + 4, rx); p.w8(q + 6, lx); p.w8(q + 7, ly)
def st():
    return p.rf(b + 0x558, 3), p.rf(0xFF800, 2), p.rf(0xFF820, 2)
rx, sg, lx, ly, sm = int(sys.argv[1], 0), float(sys.argv[2]), int(sys.argv[3], 0), int(sys.argv[4], 0), float(sys.argv[5])
hold(rx, 0x80, 0x80, sg); hold(0x80, 0x80, 0x80, 0.3)
p0, d, o = st(); print("tras girar: cam", [round(x, 2) for x in d], "orig", [round(x, 2) for x in o])
hold(0x80, lx, ly, sm); p1, d1, o1 = st(); hold(0x80, 0x80, 0x80, 0.2)
mx, mz = p1[0] - p0[0], p1[2] - p0[2]; n = math.hypot(mx, mz) or 1
print(f"movimiento ({mx/n:.2f},{mz/n:.2f}) dist {n:.1f}; cam ahora", [round(x, 2) for x in d1])
