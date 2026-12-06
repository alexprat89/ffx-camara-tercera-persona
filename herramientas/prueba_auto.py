#!/usr/bin/env python3
"""Prueba v4b: gira la cámara a mano, espera y corre (debe ponerse sola a la espalda); luego R3.
Autor: Claude (Anthropic) · 2026-12-06"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pine import Pine
p = Pine(); b = p.r32(0x30BDD0); BUF = (0x78AE80, 0x78AEC0, 0x78AF40)
def hold(rx=0x80, lx=0x80, ly=0x80, s=0.5, b2=0xFF):
    t = time.time()
    while time.time() - t < s:
        for q in BUF: p.w8(q + 4, rx); p.w8(q + 6, lx); p.w8(q + 7, ly); p.w8(q + 2, b2)
    for q in BUF: p.w8(q + 4, 0x80); p.w8(q + 6, 0x80); p.w8(q + 7, 0x80); p.w8(q + 2, 0xFF)
def info(t):
    a = p.rf(b + 0x578); dx, dz = p.rf(0xFF800, 2)
    print(f"{t:22s} mira=({math.cos(a):5.2f},{math.sin(a):5.2f}) cam=({dx:5.2f},{dz:5.2f}) dot={math.cos(a)*dx+math.sin(a)*dz:5.2f}")
info("inicio")
hold(rx=0xFF, s=0.8); info("tras girar a mano")
hold(s=2.2); info("quieto 2 s")
hold(ly=0x00, s=3.0); info("corriendo 3 s")
hold(rx=0x00, s=1.2); info("girada otra vez")
hold(s=0.3); hold(b2=0xFB, s=0.15); hold(s=1.2); info("tras R3")
