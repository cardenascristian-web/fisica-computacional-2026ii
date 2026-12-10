"""Pruebas fisicas y numericas PASS/FAIL (sin depender del informe).

Cada prueba se ejecuta con los mismos archivos Fortran que se entregan.
Cuando la biblioteca F2PY esta instalada se verifica tambien contra el
motor nativo. Una falla se reporta explicitamente, nunca se maquilla.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
from configuracion import condiciones_iniciales, n_y_paso, PERIODO_REFERENCIA
from motor import simular,motor_disponible
from fisica import energia_total, error_energia, error_retorno, centro_masa,momento_lineal,momento_angular,separacion
from fourier import fft_propia,ifft_propia,espectro_orbital

BASE=Path(__file__).resolve().parent

def verificar(motor='auto', guardar=True):
    resultados=[]
    def caso(nombre, prueba, detalle):
        ok=bool(prueba)
        resultados.append((nombre,ok,str(detalle)))
        print(f'[{"PASS" if ok else "FAIL"}] {nombre}: {detalle}')

    nombre_motor,_=motor_disponible(motor)
    print(f'Motor comprobado: {nombre_motor}')
    r0,v0=condiciones_iniciales()
    # 1. Fuerzas conocidas. Tres masas iguales en x=-1,0,1.
    r=np.array([[-1.,1.,0.],[0.,0.,0.]],order='F')
    v=np.zeros((2,3),order='F')
    xx=simular(r,v,1,1.e-5,motor)
    aceleracion=(xx.v[:,:,-1]-v)/1.e-5
    err=float(np.max(np.abs(aceleracion-np.array([[1.25,-1.25,0.],[0.,0.,0.]]))))
    caso('1. Fuerza gravitacional simetrica',err < 1e-6,f'error max = {err:.2e}')

    # 2. Condiciones iniciales y energia calculadas independientemente.
    E0=float(energia_total(r0,v0))
    p0=np.sum(v0,axis=1)
    cm0=np.mean(r0,axis=1)
    caso('2. Condiciones fisicas iniciales',
          abs(E0+1.2871419917663258)<1e-11 and np.max(abs(p0))<1e-14 and np.max(abs(cm0))<1e-14,
          f'E0={E0:.12f}; |P0|={np.linalg.norm(p0):.1e}; |CM0|={np.linalg.norm(cm0):.1e}')

    n,h=n_y_paso(PERIODO_REFERENCIA,.001)
    x=simular(r0,v0,n,h,motor)
    err_e=float(np.max(error_energia(x.r,x.v)))
    caso('3. Conservacion de energia',err_e < 1e-9,f'max |ΔE/E0|={err_e:.2e} (limite 1e-9)')

    pp=momento_lineal(x.v);cm=centro_masa(x.r);L=momento_angular(x.r,x.v)
    err_p=float(np.max(np.linalg.norm(pp-pp[:,[0]],axis=0)))
    err_cm=float(np.max(np.linalg.norm(cm-cm[:,[0]],axis=0)))
    err_l=float(np.max(np.abs(L-L[0])))
    caso('4. Momento lineal, centro de masa y momento angular',
         max(err_p,err_cm,err_l)<1e-9,
         f'errores P={err_p:.1e}, CM={err_cm:.1e}, L={err_l:.1e}')

    ret=error_retorno(x.r,x.v)
    caso('5. Retorno orbital cerca del periodo de referencia',ret<1e-5,
         f'||y(T)-y(0)||={ret:.2e}; piso de cierre por redondeo en datos iniciales')

    # 6. Convergencia relativa a referencia numerica con la misma IC truncada.
    nref,href=n_y_paso(PERIODO_REFERENCIA,5e-5)
    ref=simular(r0,v0,nref,href,motor)
    yf=np.r_[ref.r[:,:,-1].ravel(),ref.v[:,:,-1].ravel()]
    pasos=[0.04,0.02,0.01,0.005,0.0025]
    pares=[]
    for pedido in pasos:
        nn,hh=n_y_paso(PERIODO_REFERENCIA,pedido)
        q=simular(r0,v0,nn,hh,motor)
        y=np.r_[q.r[:,:,-1].ravel(),q.v[:,:,-1].ravel()]
        pares.append((hh,np.linalg.norm(y-yf)))
    orden=float(np.polyfit(np.log([z[0] for z in pares]),np.log([z[1] for z in pares]),1)[0])
    caso('6. Convergencia temporal de RK4',3.8<=orden<=4.6,
         f'orden medido = {orden:.3f} (intervalo 3.8 a 4.6)')

    # 7. Fourier propio comparado con la definicion confiable, solo como test.
    rng=np.random.default_rng(2026)
    a=rng.normal(size=32)+1j*rng.normal(size=32)
    dft_diff=float(np.max(np.abs(fft_propia(a)-np.fft.fft(a))))
    idft_diff=float(np.max(np.abs(ifft_propia(fft_propia(a))-a)))
    caso('7. FFT propia e inversa',max(dft_diff,idft_diff)<1e-11,
         f'error respecto a definicion NumPy = {dft_diff:.2e}; inversa = {idft_diff:.2e}')

    # 8. Periodo de una señal orbital calculado por FFT propia.
    nn,hh=n_y_paso(12*PERIODO_REFERENCIA,0.004)
    largo=simular(r0,v0,nn,hh,motor)
    esp=espectro_orbital(largo,factor_relleno=8)
    erp=abs(esp['periodo_estimado']/PERIODO_REFERENCIA-1.)
    caso('8. Periodo orbital mediante FFT',erp < 0.005,
         f'T_FFT={esp["periodo_estimado"]:.8f}; error relativo={erp:.2e} (limite 0.5 %)')

    # 9. Perturbacion de velocidades opuestas conserva P inicial.
    delta=1e-3
    rp,vp=condiciones_iniciales(delta)
    caso('9. Perturbacion con P(0) conservado',
         float(np.linalg.norm(vp.sum(axis=1)-v0.sum(axis=1)))<1e-12 and
         float(np.linalg.norm(vp-v0))>1e-4,
         f'|ΔP(0)|={np.linalg.norm(vp.sum(axis=1)-v0.sum(axis=1)):.1e}; δ={delta:g}')

    # 10. La perturbacion genera separacion apreciable, no se interpreta como
    # demostracion de caos ni de exponente de Lyapunov positivo.
    nn,hh=n_y_paso(4*PERIODO_REFERENCIA,.002)
    o=simular(r0,v0,nn,hh,motor)
    q=simular(rp,vp,nn,hh,motor)
    sf=float(separacion(o.r,q.r)[-1])
    caso('10. Separacion de trayectorias perturbadas',sf>0.01 and np.isfinite(sf),
         f'separacion final RMS={sf:.6f} (umbral ilustrativo > 0.01)')

    # Test extra entre dos interfaces del mismo nucleo, si ambas disponibles.
    if nombre_motor=='f2py':
        try:
            a=simular(r0,v0,100,0.001,'f2py')
            b=simular(r0,v0,100,0.001,'nativo')
        except RuntimeError:
            print('[INFO] Prueba cruzada opcional: no hay ejecutable nativo, no se cuenta.')
        else:
            err_cross=float(max(np.max(abs(a.r-b.r)),np.max(abs(a.v-b.v))))
            caso('11. Equivalencia F2PY y Fortran nativo',err_cross<1e-12,f'error max={err_cross:.2e}')
    aprobados=sum(x[1] for x in resultados)
    print(f'\nRESULTADO: {aprobados}/{len(resultados)} PASS')
    if guardar:
        texto='Motor: '+nombre_motor+'\n'+'\n'.join(
            f'[{"PASS" if ok else "FAIL"}] {nombre} — {detalle}' for nombre,ok,detalle in resultados)
        texto+=f'\n\nRESULTADO: {aprobados}/{len(resultados)} PASS\n'
        ruta=BASE/'resultados'/'verificacion.txt'
        ruta.parent.mkdir(parents=True,exist_ok=True)
        ruta.write_text(texto,encoding='utf-8')
    return aprobados==len(resultados)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Suite automatizada del proyecto final')
    parser.add_argument('--motor',choices=['auto','nativo','f2py'],default='auto')
    args=parser.parse_args()
    raise SystemExit(0 if verificar(args.motor) else 1)
