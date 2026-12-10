"""Figuras reproducibles para el articulo y la sustentacion.

Ninguna figura usa datos inventados: siempre recibe arreglos calculados
por el nucleo de Fortran y guardados por experimentos.py o demo.py.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

COLORES=('#2563eb','#e11d48','#059669')


def guardar(fig, ruta):
    ruta=Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=220, bbox_inches='tight')
    plt.close(fig)


def orbitas(tray, ruta):
    fig,ax=plt.subplots(figsize=(7.6,5.2))
    # Los tres cuerpos describen una misma figura geometrica con desfase.
    # Dibujar las tres curvas completas superpuestas ocultaria dos colores.
    ax.plot(tray.r[0,0],tray.r[1,0],c='#64748b',alpha=.55,lw=1.25,
            label='Trayectoria geométrica compartida')
    tercio=max(2,(len(tray.t)-1)//3)
    for k in range(3):
        ax.plot(tray.r[0,k,:tercio], tray.r[1,k,:tercio],
                c=COLORES[k],lw=2.4,label=f'Cuerpo {k+1}: primer tercio')
        ax.scatter(tray.r[0,k,0],tray.r[1,k,0],color=COLORES[k],s=50,edgecolors='white',zorder=4)
    ax.set(xlabel='x (adimensional)', ylabel='y (adimensional)',title='Trayectoria periódica en forma de ocho')
    ax.axis('equal');ax.grid(alpha=.25);ax.legend(loc='upper right',fontsize=8);guardar(fig,ruta)


def conservacion(t,err_energia,err_momento,err_centro,err_angular,ruta):
    fig,ax=plt.subplots(figsize=(8.0,4.9))
    for serie,nombre in ((err_energia,'Error relativo de energía'),
                         (err_momento,'Variación de momento lineal'),
                         (err_centro,'Desplazamiento del centro de masa'),
                         (err_angular,'Variación de momento angular')):
        ax.semilogy(t,np.maximum(np.asarray(serie),1e-17),label=nombre,lw=1.4)
    ax.set(xlabel='Tiempo (adimensional)',ylabel='Error absoluto o relativo (escala log)',
           title='Conservación de magnitudes físicas')
    ax.grid(which='both',alpha=.22);ax.legend(fontsize=8);guardar(fig,ruta)


def convergencia(datos,ruta):
    h=np.array([x['paso_efectivo'] for x in datos]); e=np.array([x['error_estado_vs_referencia'] for x in datos]);
    fig,ax=plt.subplots(figsize=(7.3,4.9))
    ax.loglog(h,e,'o-',lw=1.7,label='Error de estado final frente a referencia fina')
    usados=np.array([x['para_ajuste'] for x in datos],dtype=bool)
    cc=np.polyfit(np.log(h[usados]),np.log(e[usados]),1)
    hf=np.geomspace(min(h[usados]),max(h[usados]),100)
    ax.loglog(hf,np.exp(cc[1])*hf**cc[0],'--',label=f'Ajuste (orden observado {cc[0]:.2f})')
    ax.set(xlabel='Paso temporal Δt',ylabel='Error de estado al final de un período',
           title='Convergencia de RK4 y límite por redondeo')
    ax.grid(which='both',alpha=.25);ax.legend(fontsize=8);guardar(fig,ruta)


def energia_vs_paso(datos,ruta):
    h=np.array([x['paso_efectivo'] for x in datos]); e=np.array([x['error_relativo_energia_max'] for x in datos]);
    fig,ax=plt.subplots(figsize=(7.3,4.8));ax.loglog(h,np.maximum(e,1e-17),'o-')
    ax.set(xlabel='Paso temporal Δt',ylabel='Error relativo máximo de energía',
           title='Control del error energético al refinar la malla temporal')
    ax.grid(which='both',alpha=.25);guardar(fig,ruta)


def espectro(datos,ruta):
    f=datos['frecuencias']; a=datos['amplitud'];freq=datos['frecuencia_estimada']
    fig,ax=plt.subplots(figsize=(7.8,4.6));mask=(f<=1.0)
    ax.plot(f[mask],a[mask],lw=1.4)
    ax.axvline(freq,color='crimson',ls='--',label=f'Fundamental estimada: {freq:.6f} ciclos/u.t.')
    ax.set(xlabel='Frecuencia (ciclos / tiempo adimensional)',ylabel='Amplitud normalizada',
           title='Espectro orbital con FFT propia (radix 2)')
    ax.grid(alpha=.25);ax.legend(fontsize=8);guardar(fig,ruta)


def perturbacion(tray_ref,tray_pert,separaciones,delta,ruta):
    fig,(ax,ay)=plt.subplots(1,2,figsize=(11.4,4.7))
    for i in range(3):
        ax.plot(tray_ref.r[0,i],tray_ref.r[1,i],c=COLORES[i],lw=1.3)
        ax.plot(tray_pert.r[0,i],tray_pert.r[1,i],c=COLORES[i],lw=1,ls='--')
    ax.set(xlabel='x',ylabel='y',title='Órbitas: referencia (sólida) y perturbada (trazos)')
    ax.axis('equal');ax.grid(alpha=.23)
    ay.plot(tray_ref.t,separaciones,color='#7c3aed')
    ay.set(xlabel='Tiempo adimensional', ylabel='Separación RMS espacial',
           title=f'Perturbación opuesta ±{delta:g} en vx de cuerpos 1 y 2')
    ay.grid(alpha=.25);fig.tight_layout();guardar(fig,ruta)


def velocidad(y,ruta):
    fig,ax=plt.subplots(figsize=(7.5,4.8));ax.plot(y.t,y.v[0,0],label='vx cuerpo 1');ax.plot(y.t,y.v[1,0],label='vy cuerpo 1')
    ax.set(xlabel='Tiempo adimensional',ylabel='Velocidad adimensional',title='Componentes de velocidad del primer cuerpo')
    ax.grid(alpha=.23);ax.legend();guardar(fig,ruta)
