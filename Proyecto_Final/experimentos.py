"""Experimentos cuantitativos de la propuesta aprobada.

Produce resultados/ (CSV/JSON) y figuras/ (PNG) desde simulaciones propias.
Uso: python experimentos.py --motor auto
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from configuracion import (condiciones_iniciales,n_y_paso,PERIODO_REFERENCIA,PASOS_PROPUESTA)
from motor import simular
from fisica import (energia_total,error_energia,error_retorno,centro_masa,
                    momento_lineal,momento_angular,separacion)
from fourier import espectro_orbital
import graficar

BASE=Path(__file__).resolve().parent


def guardar_csv(ruta, columnas, encabezado):
    ruta.parent.mkdir(parents=True,exist_ok=True)
    np.savetxt(ruta,np.column_stack(columnas),delimiter=',',header=encabezado,comments='',fmt='%.15e')


def realizar(motor='auto', destino=BASE, imprimir=True):
    destino=Path(destino)
    resultados=destino/'resultados'; figuras=destino/'figuras'
    resultados.mkdir(parents=True,exist_ok=True);figuras.mkdir(parents=True,exist_ok=True)
    r0,v0=condiciones_iniciales()
    T=PERIODO_REFERENCIA
    # Simulacion de un ciclo: conserva los estados, utiles en tablas y graficas.
    n,h=n_y_paso(T,0.001)
    orbita=simular(r0,v0,n,h,motor)
    e=energia_total(orbita.r,orbita.v)
    p=momento_lineal(orbita.v); cm=centro_masa(orbita.r); l=momento_angular(orbita.r,orbita.v)
    indice=np.unique(np.r_[np.arange(0,n+1,max(1,n//1000)),n])
    guardar_csv(resultados/'orbita_ocho.csv',
       [orbita.t[indice]]+[orbita.r[axis,c,indice] for c in range(3) for axis in range(2)] +
       [orbita.v[axis,c,indice] for c in range(3) for axis in range(2)],
       't,r1x,r1y,r2x,r2y,r3x,r3y,v1x,v1y,v2x,v2y,v3x,v3y')
    guardar_csv(resultados/'invariantes.csv',
       [orbita.t[indice],e[indice],error_energia(orbita.r,orbita.v)[indice],
        p[0,indice],p[1,indice],cm[0,indice],cm[1,indice],l[indice]],
       't,energia,error_relativo_E,Px,Py,CMx,CMy,Lz')
    graficar.orbitas(orbita,figuras/'01_orbita_en_ocho.png')
    graficar.conservacion(orbita.t,error_energia(orbita.r,orbita.v),
       np.linalg.norm(p-p[:,[0]],axis=0),np.linalg.norm(cm-cm[:,[0]],axis=0),
       np.abs(l-l[0]),figuras/'02_conservacion.png')
    graficar.velocidad(orbita,figuras/'03_velocidad.png')

    # Referencia interna de refinamiento: mismas condiciones truncadas, sin
    # compararlas incorrectamente con una solucion periodica exacta.
    nr,hr=n_y_paso(T,5e-5)
    referencia=simular(r0,v0,nr,hr,motor)
    y_ref=np.r_[referencia.r[:,:,-1].ravel(),referencia.v[:,:,-1].ravel()]
    h_solicitados=sorted(set(PASOS_PROPUESTA+(0.04,0.02,0.005,0.0025)),reverse=True)
    registros=[]
    for pedido in h_solicitados:
        n,h=n_y_paso(T,pedido)
        x=simular(r0,v0,n,h,motor)
        y=np.r_[x.r[:,:,-1].ravel(),x.v[:,:,-1].ravel()]
        registros.append({'paso_solicitado':pedido,'paso_efectivo':h,'n_pasos':n,
                          'error_estado_vs_referencia':float(np.linalg.norm(y-y_ref)),
                          'error_relativo_energia_max':float(np.max(error_energia(x.r,x.v))),
                          'error_retorno':error_retorno(x.r,x.v),
                          'para_ajuste':pedido in (0.04,0.02,0.01,0.005,0.0025)})
    guardar_csv(resultados/'convergencia.csv',
       [[r['paso_solicitado'] for r in registros],[r['paso_efectivo'] for r in registros],
        [r['n_pasos'] for r in registros],[r['error_estado_vs_referencia'] for r in registros],
        [r['error_relativo_energia_max'] for r in registros],[r['error_retorno'] for r in registros]],
       'h_solicitado,h_efectivo,n_pasos,error_estado_vs_referencia,error_relativo_energia_max,error_retorno')
    graficar.convergencia(registros,figuras/'04_convergencia_rk4.png')
    graficar.energia_vs_paso(registros,figuras/'05_energia_vs_paso.png')
    usar=[r for r in registros if r['para_ajuste']]
    orden=float(np.polyfit(np.log([r['paso_efectivo'] for r in usar]),
                           np.log([r['error_estado_vs_referencia'] for r in usar]),1)[0])

    # Frecuencia en el tiempo. El espectro es calculado mediante FFT propia.
    nf,hf=n_y_paso(12*T,0.004)
    largo=simular(r0,v0,nf,hf,motor)
    esp=espectro_orbital(largo,factor_relleno=8)
    sel=(esp['frecuencias']<=1.0)
    guardar_csv(resultados/'espectro_fourier.csv',
       [esp['frecuencias'][sel],esp['amplitud'][sel]],'frecuencia_ciclos_por_unidad_t,amplitud_normalizada')
    graficar.espectro(esp,figuras/'06_espectro_fourier.png')

    # Perturbacion en velocidades opuestas; impulso total y centro de masa no cambian.
    delta=0.001
    npasos,h=n_y_paso(4*T,0.002)
    original=simular(r0,v0,npasos,h,motor)
    rp,vp=condiciones_iniciales(delta)
    perturbada=simular(rp,vp,npasos,h,motor)
    desv=separacion(original.r,perturbada.r)
    sel=np.unique(np.r_[np.arange(0,npasos+1,max(1,npasos//1200)),npasos])
    guardar_csv(resultados/'perturbacion.csv',
       [original.t[sel],desv[sel]] +
       [original.r[axis,c,sel] for c in range(3) for axis in range(2)] +
       [perturbada.r[axis,c,sel] for c in range(3) for axis in range(2)],
       't,separacion_rms,r1x_ref,r1y_ref,r2x_ref,r2y_ref,r3x_ref,r3y_ref,r1x_pert,r1y_pert,r2x_pert,r2y_pert,r3x_pert,r3y_pert')
    graficar.perturbacion(original,perturbada,desv,delta,figuras/'07_perturbaciones.png')

    resumen={
      'autores':['Cristian Andres Cardenas Munoz','Juan Manuel Rosero Garcia'],
      'motor_utilizado':orbita.motor,'integrador':'Runge-Kutta clasico RK4, propio en Fortran',
      'unidades':'adimensionales G=m1=m2=m3=1',
      'fuente_condiciones':'Propuesta aprobada; Chenciner y Montgomery (2000)',
      'periodo_referencia':T,'energia_inicial':float(e[0]),
      'error_relativo_energia_max_un_ciclo':float(np.max(error_energia(orbita.r,orbita.v))),
      'retorno_estado_un_ciclo':error_retorno(orbita.r,orbita.v),
      'error_momento_lineal_max':float(np.max(np.linalg.norm(p-p[:,[0]],axis=0))),
      'error_centro_masa_max':float(np.max(np.linalg.norm(cm-cm[:,[0]],axis=0))),
      'error_momento_angular_max':float(np.max(np.abs(l-l[0]))),
      'orden_rk4_observado':orden,
      'referencia_convergencia':{'dt':hr,'pasos':nr,'tipo':'referencia numerica con los mismos valores iniciales truncados'},
      'convergencia':registros,
      'fourier':{'periodo_estimado':esp['periodo_estimado'],'frecuencia_estimada':esp['frecuencia_estimada'],
                 'error_relativo_periodo':abs(esp['periodo_estimado']/T-1.),
                 'frecuencia_pico_mayor':esp['frecuencia_pico_mayor'],
                 'ciclos_simulados':12,'n_fft':esp['n_fft']},
      'perturbacion':{'delta_velocidad_opuesta':delta,'separacion_rms_final':float(desv[-1]),
                      'separacion_maxima':float(np.max(desv)),
                      'momento_lineal_inicial_perturbado':np.sum(vp,axis=1).tolist(),
                      'ciclos_simulados':4}
    }
    (resultados/'resumen_resultados.json').write_text(json.dumps(resumen,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if imprimir:
        print('Motor:',orbita.motor)
        print(f'Energia inicial: {e[0]:.12f}; error relativo maximo: {resumen["error_relativo_energia_max_un_ciclo"]:.3e}')
        print(f'Error de retorno al periodo de referencia: {resumen["retorno_estado_un_ciclo"]:.3e}')
        print(f'Orden RK4 observado: {orden:.3f}')
        print(f'Periodo estimado con FFT propia: {esp["periodo_estimado"]:.8f}; referencia {T:.8f}')
        print(f'Separacion RMS final con delta={delta:g}: {desv[-1]:.8f}')
        print(f'Se guardaron resultados en {resultados} y siete figuras en {figuras}.')
    return resumen


if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Genera los experimentos de tres cuerpos desde Fortran')
    ap.add_argument('--motor',choices=['auto','nativo','f2py'],default='auto')
    args=ap.parse_args()
    realizar(args.motor)
