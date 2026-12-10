"""Animacion opcional para la sustentacion; datos calculados por RK4 de Fortran.

Guarda GIF (Pillow) para que pueda abrirse sin instalar codecs de video.
"""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from configuracion import condiciones_iniciales,PERIODO_REFERENCIA,n_y_paso
from motor import simular

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--motor',choices=['auto','nativo','f2py'],default='auto')
    ap.add_argument('--fotogramas',type=int,default=160)
    ap.add_argument('--fps',type=int,default=20)
    args=ap.parse_args()
    if args.fotogramas < 20 or args.fotogramas > 600: ap.error('fotogramas entre 20 y 600')
    r0,v0=condiciones_iniciales()
    n,h=n_y_paso(PERIODO_REFERENCIA,0.002)
    tr=simular(r0,v0,n,h,args.motor)
    fig,ax=plt.subplots(figsize=(8.0,5.2)); ax.set_aspect('equal',adjustable='box')
    ax.set(xlim=(-1.23,1.23),ylim=(-0.65,0.65),xlabel='x (adimensional)',ylabel='y (adimensional)',
           title='Problema gravitacional de tres cuerpos — RK4 en Fortran')
    ax.grid(alpha=.25)
    ax.plot(tr.r[0,0],tr.r[1,0],lw=1.1,c='gray',alpha=.55,label='Órbita periódica en ocho')
    colores=['#2563eb','#e11d48','#059669']
    artistas=[];colas=[]
    for i in range(3):
        col,=ax.plot([],[],lw=1.5,color=colores[i],alpha=.85)
        punto,=ax.plot([],[],'o',markersize=8,color=colores[i],label=f'Cuerpo {i+1}')
        artistas.append(punto); colas.append(col)
    ax.legend(loc='upper right',fontsize=8)
    tiempos=np.linspace(0,n,args.fotogramas,dtype=int)
    def dibujar(frame):
        k=tiempos[frame]
        for i in range(3):
            artistas[i].set_data([tr.r[0,i,k]],[tr.r[1,i,k]])
            kk=max(0,k-n//7)
            colas[i].set_data(tr.r[0,i,kk:k+1],tr.r[1,i,kk:k+1])
        return artistas+colas
    anim=FuncAnimation(fig,dibujar,frames=args.fotogramas,interval=1000/args.fps,blit=True)
    ruta=Path(__file__).resolve().parent/'figuras'/'09_animacion_orbita.gif'
    anim.save(ruta,writer=PillowWriter(fps=args.fps),dpi=95)
    plt.close(fig)
    print('Animacion generada:',ruta)
