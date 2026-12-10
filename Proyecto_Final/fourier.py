"""FFT propia de Cooley-Tukey radix 2, vinculada al taller 11a.

No se utiliza np.fft para calcular el espectro. NumPy solamente proporciona
arreglos, exponenciales y operaciones vectorizadas para las mariposas.
"""
import numpy as np


def siguiente_potencia_dos(n):
    return 1 << (int(n)-1).bit_length()


def fft_propia(datos):
    x=np.asarray(datos, dtype=np.complex128).reshape(-1)
    n=x.size
    if n==0 or n&(n-1):
        raise ValueError('La FFT propia requiere longitud potencia de dos (>0).')
    bits=n.bit_length()-1
    indices=np.arange(n,dtype=np.int64)
    invertidos=np.zeros(n,dtype=np.int64)
    for b in range(bits):
        invertidos=(invertidos<<1)|((indices>>b)&1)
    f=x[invertidos].copy()
    ancho=2
    while ancho<=n:
        mitad=ancho//2
        bloques=f.reshape(-1, ancho)
        pares=bloques[:,:mitad].copy()
        impares=bloques[:,mitad:].copy()
        giro=np.exp(-2j*np.pi*np.arange(mitad)/ancho)
        producto=impares*giro[None,:]
        bloques[:,:mitad]=pares+producto
        bloques[:,mitad:]=pares-producto
        ancho*=2
    return f


def ifft_propia(coeficientes):
    x=np.asarray(coeficientes, dtype=complex)
    return np.conj(fft_propia(np.conj(x)))/x.size


def espectro_orbital(trayectoria, factor_relleno=16):
    """Analiza x,y del primer cuerpo; identifica componente orbital.

    La simetria del ocho introduce armonicos. Se selecciona el primer
    pico local prominente (amplitud >=15 % del maximo), sin utilizar
    el periodo de referencia para calcular la frecuencia fundamental.
    """
    t=trayectoria.t
    senales=[trayectoria.r[j,0,:] for j in (0,1)]
    n=len(t)
    dt=t[1]-t[0]
    ventana=np.hanning(n)
    nfft=siguiente_potencia_dos(max(32,n*factor_relleno))
    coef=[]
    for s in senales:
        entrada=np.zeros(nfft, dtype=np.complex128)
        entrada[:n]=(s-s.mean())*ventana
        coef.append(fft_propia(entrada))
    freq=np.arange(nfft//2+1)/(nfft*dt)
    amp=np.sqrt(np.abs(coef[0][:len(freq)])**2+np.abs(coef[1][:len(freq)])**2)
    amp=amp/np.max(amp[1:])
    # Primer pico local claramente resuelto y prominente, sin consultar T.
    # El corte minimo descarta tendencias tan lentas como la propia ventana.
    picos=np.where((amp[1:-1]>amp[:-2]) & (amp[1:-1]>=amp[2:]))[0]+1
    picos=picos[(freq[picos]>2.0/t[-1]) & (freq[picos]<1.0) & (amp[picos]>=0.15)]
    if picos.size==0:
        raise ValueError('No se identifico una componente fundamental prominente.')
    k=int(picos[0])
    # Interpolacion parabolica del logaritmo de amplitud entre tres bins.
    y=np.log(np.maximum(amp[k-1:k+2], 1e-300))
    denom=y[0]-2*y[1]+y[2]
    desloc=0.5*(y[0]-y[2])/denom if abs(denom)>1e-14 else 0.
    desloc=float(np.clip(desloc,-1,1))
    f_refinada=(k+desloc)/(nfft*dt)
    return {'frecuencias':freq, 'amplitud':amp, 'frecuencia_estimada':float(f_refinada),
            'periodo_estimado':float(1./f_refinada), 'frecuencia_pico_mayor':float(freq[np.argmax(amp[1:])+1]),
            'n_fft':nfft, 'duracion':float(t[-1])}
