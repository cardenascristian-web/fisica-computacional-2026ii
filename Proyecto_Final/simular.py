"""Simulacion configurable de la orbita de tres cuerpos para uso independiente."""
import argparse
from pathlib import Path
import numpy as np
from configuracion import condiciones_iniciales,PERIODO_REFERENCIA,n_y_paso
from motor import simular
from fisica import energia_total,error_energia,error_retorno

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Trayectoria de tres cuerpos con RK4 en Fortran.')
    p.add_argument('--dt',type=float,default=0.001,help='Paso temporal aproximado')
    p.add_argument('--ciclos',type=float,default=1.,help='Duracion en periodos de referencia')
    p.add_argument('--delta',type=float,default=0.,help='Perturbacion opuesta en vx')
    p.add_argument('--motor',choices=['auto','f2py','nativo'],default='auto')
    p.add_argument('--salida',default='resultados/simulacion_personalizada.npz')
    args=p.parse_args()
    r0,v0=condiciones_iniciales(args.delta)
    n,h=n_y_paso(args.ciclos*PERIODO_REFERENCIA,args.dt)
    tray=simular(r0,v0,n,h,args.motor)
    destino=Path(__file__).resolve().parent/args.salida
    destino.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(destino,t=tray.t,r=tray.r,v=tray.v)
    print(f'Motor {tray.motor}; pasos {n}; dt efectivo {h:.9g}; salida {destino}')
    print(f'Energia inicial: {float(energia_total(r0,v0)):.12f}')
    print(f'Error relativo maximo E: {max(error_energia(tray.r,tray.v)):.3e}')
    print(f'Error retorno estado: {error_retorno(tray.r,tray.v):.3e}')
