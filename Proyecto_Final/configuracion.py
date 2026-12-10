"""Parametros y condiciones iniciales publicados en la propuesta aprobada.

Referencia de las condiciones iniciales: Chenciner y Montgomery,
Annals of Mathematics 152 (2000), 881-901.
Las cifras estan truncadas a las disponibles en la propuesta: por tanto,
la orbita no cierra matematicamente de forma exacta aunque el integrador sea preciso.
"""
from __future__ import annotations
import numpy as np

PERIODO_REFERENCIA = 6.3259139
G = 1.0
MASAS = np.ones(3, dtype=np.float64)
PASOS_PROPUESTA = (1e-2, 5e-3, 1e-3, 5e-4, 1e-4)


def condiciones_iniciales(perturbacion: float = 0.0):
    """Devuelve r,v de forma (2,3). +/-delta mantiene P(0)=0."""
    r1 = np.array([0.97000436, -0.24308753], dtype=np.float64)
    v1 = np.array([-0.466203685, -0.43236573], dtype=np.float64)
    r = np.column_stack((r1, -r1, np.zeros(2)))
    v = np.column_stack((v1, v1, -2.0*v1))
    v[0, 0] += perturbacion
    v[0, 1] -= perturbacion
    return np.asfortranarray(r), np.asfortranarray(v)


def n_y_paso(t_final: float, paso_solicitado: float):
    """Ajusta h para que el ultimo instante sea exactamente t_final."""
    if paso_solicitado <= 0 or t_final <= 0:
        raise ValueError('El tiempo final y el paso temporal deben ser positivos.')
    n = int(round(t_final / paso_solicitado))
    if n < 1:
        raise ValueError('El paso temporal es mayor que la ventana de simulacion.')
    return n, t_final/n
