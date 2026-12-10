"""Reproduce experimentos, figuras y todas las pruebas del proyecto.

Ejemplos: python ejecutar_todo.py --motor nativo
          python ejecutar_todo.py --motor f2py
"""
import argparse
from experimentos import realizar
from verificacion import verificar

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Ejecucion reproducible del proyecto final')
    p.add_argument('--motor',choices=['auto','nativo','f2py'],default='auto')
    args=p.parse_args()
    realizar(motor=args.motor)
    ok=verificar(motor=args.motor)
    if not ok:
        raise SystemExit('Al menos una verificacion fallo. Revisar resultados/verificacion.txt')
    print('Todos los calculos y verificaciones terminaron correctamente.')
