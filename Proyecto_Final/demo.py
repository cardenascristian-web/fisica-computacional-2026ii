"""Demostracion parametrica para la sustentacion de 15 minutos.

Ejemplo: python demo.py --delta 0.001 --dt 0.002 --ciclos 2
Cambiar --delta o --dt en vivo y comparar los valores de error.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
from configuracion import condiciones_iniciales,PERIODO_REFERENCIA,n_y_paso
from motor import simular
from fisica import error_energia,separacion,momento_lineal
import graficar

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Demostracion del problema de los tres cuerpos')
    p.add_argument('--delta',type=float,default=0.001,help='Perturbacion opuesta vx (±delta)')
    p.add_argument('--dt',type=float,default=0.002,help='Paso aproximado en tiempo adimensional')
    p.add_argument('--ciclos',type=float,default=2.,help='Numero de periodos de referencia')
    p.add_argument('--motor',choices=['auto','f2py','nativo'],default='auto')
    args=p.parse_args()
    if abs(args.delta)>0.05: p.error('Usa |delta| <= 0.05 en la demostracion para evitar cambios de regimen no previstos')
    r0,v0=condiciones_iniciales()
    r1,v1=condiciones_iniciales(args.delta)
    n,h=n_y_paso(args.ciclos*PERIODO_REFERENCIA,args.dt)
    base=simular(r0,v0,n,h,args.motor)
    perturbada=simular(r1,v1,n,h,args.motor)
    d=separacion(base.r,perturbada.r)
    error_base=float(np.max(error_energia(base.r,base.v)))
    error_pert=float(np.max(error_energia(perturbada.r,perturbada.v)))
    ruta=Path(__file__).resolve().parent/'figuras'/'08_demostracion_en_vivo.png'
    graficar.perturbacion(base,perturbada,d,args.delta,ruta)
    print(f'Motor: {base.motor}; ciclos: {args.ciclos:g}; pasos: {n}; Δt real: {h:.8g}')
    print(f'Error energía referencia: {error_base:.3e}; perturbada: {error_pert:.3e}')
    print(f'Variación de P inicial: {np.linalg.norm(momento_lineal(v1)-momento_lineal(v0)):.3e}')
    print(f'Separación espacial RMS final: {d[-1]:.8g}')
    print('Figura generada:',ruta)
