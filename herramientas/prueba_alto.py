#!/usr/bin/env python3
"""Mueve el stick derecho (RX, RY) un tiempo y muestra altura y dirección de la cámara. Autor: Claude (Anthropic) · 2026-12-05
Uso: prueba_alto.py RX RY segundos"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pine import Pine
p = Pine(); BUF = (0x78AE80, 0x78AEC0, 0x78AF40)
rx, ry, s = int(sys.argv[1], 0), int(sys.argv[2], 0), float(sys.argv[3])
t = time.time()
while time.time() - t < s:
    for q in BUF: p.w8(q + 4, rx); p.w8(q + 5, ry)
for q in BUF: p.w8(q + 4, 0x80); p.w8(q + 5, 0x80)
time.sleep(0.5)
print("altura", round(p.rf(0xFF830), 1), "vel", [round(v, 4) for v in p.rf(0xFF834, 2)], "dir", [round(v, 2) for v in p.rf(0xFF800, 2)])
