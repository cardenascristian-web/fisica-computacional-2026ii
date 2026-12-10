"""Conexion con el motor propio Fortran (F2PY o ejecutable nativo).

Ambos motores usan *exactamente* modulo_tres_cuerpos.f90. No se delega
la solucion gravitacional a ninguna biblioteca cientifica externa.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import os
import subprocess
import tempfile
import numpy as np

BASE = Path(__file__).resolve().parent


@dataclass
class Trayectoria:
    t: np.ndarray
    r: np.ndarray              # (2,3,n+1)
    v: np.ndarray              # (2,3,n+1)
    motor: str


def motor_disponible(preferido: str = 'auto'):
    if preferido not in ('auto', 'f2py', 'nativo'):
        raise ValueError('Motor debe ser auto, f2py o nativo.')
    if preferido != 'nativo':
        try:
            import trescuerpos
            return 'f2py', trescuerpos.tres_cuerpos
        except ImportError as exc:
            if preferido == 'f2py':
                raise RuntimeError('La extension trescuerpos no esta compilada. Ejecuta compilar.sh o las celdas de Colab.') from exc
    ejecutable = BASE / ('motor_cli.exe' if os.name == 'nt' else 'motor_cli')
    if not ejecutable.is_file():
        if os.name == 'nt':
            raise RuntimeError('En Windows utiliza Colab, WSL o compila el ejecutable motor_cli.exe con gfortran.')
        raise RuntimeError('No existe motor_cli. Ejecuta bash compilar.sh desde Proyecto_Final/.')
    return 'nativo', ejecutable


def simular(r0, v0, n: int, dt: float, motor: str = 'auto') -> Trayectoria:
    """Integra n pasos y devuelve estados completos, incluyendo t=0.

    Rechaza entradas invalidas y detecta resultados no finitos (colisiones).
    """
    r0 = np.asfortranarray(r0, dtype=np.float64)
    v0 = np.asfortranarray(v0, dtype=np.float64)
    if r0.shape != (2,3) or v0.shape != (2,3):
        raise ValueError('r0 y v0 deben tener dimensiones (2,3).')
    if n < 1 or not np.isfinite(dt) or dt <= 0:
        raise ValueError('n debe ser positivo y dt finito y positivo.')
    for i in range(3):
        for j in range(i+1,3):
            if np.linalg.norm(r0[:,i]-r0[:,j]) < 1e-12:
                raise ValueError('Colision o separacion inicial demasiado pequena.')
    elegido, objeto = motor_disponible(motor)
    if elegido == 'f2py':
        # Firmas: (r_hist, v_hist) = trescuerpos.tres_cuerpos.integrar(n,h,r0,v0)
        r, v = objeto.integrar(int(n), float(dt), r0, v0)
    else:
        with tempfile.TemporaryDirectory(prefix='tres_cuerpos_') as temporal:
            temporal = Path(temporal)
            entrada, salida = temporal/'inicio.txt', temporal/'orbita.bin'
            valores = np.r_[r0.ravel(order='F'), v0.ravel(order='F')]
            entrada.write_text(' '.join(f'{x:.17e}' for x in valores)+'\n', encoding='utf-8')
            proceso = subprocess.run([str(objeto), str(n), f'{dt:.17g}', str(entrada), str(salida)],
                                     capture_output=True, text=True, timeout=300)
            if proceso.returncode != 0:
                raise RuntimeError(f'Error del motor Fortran: {proceso.stderr.strip()}')
            raw = np.fromfile(salida, dtype=np.float64)
            if raw.size != (n+1)*12:
                raise RuntimeError(f'Archivo binario incorrecto: {raw.size} numeros (esperados {(n+1)*12}).')
            raw = raw.reshape(n+1, 12)
            r = raw[:, :6].reshape(n+1,3,2).transpose(2,1,0).copy()
            v = raw[:, 6:].reshape(n+1,3,2).transpose(2,1,0).copy()
    if r.shape != (2,3,n+1) or v.shape != (2,3,n+1):
        raise RuntimeError('La forma de los arreglos devueltos por Fortran no coincide.')
    if not np.isfinite(r).all() or not np.isfinite(v).all():
        raise ArithmeticError('Trayectoria no finita; posible colision o inestabilidad numerica.')
    return Trayectoria(np.arange(n+1, dtype=np.float64)*dt, r, v, elegido)
