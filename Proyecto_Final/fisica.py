"""Magnitudes fisicas independientes del integrador para comprobacion."""
import numpy as np


def energia_total(r, v):
    """Energia en cada instante: r,v (2,3,n) o (2,3). G=m=1."""
    r = np.asarray(r, dtype=float)
    v = np.asarray(v, dtype=float)
    cinetica = 0.5*np.sum(v*v, axis=(0,1))
    potencial = np.zeros_like(cinetica)
    for i in range(3):
        for j in range(i+1,3):
            potencial = potencial - 1.0/np.linalg.norm(r[:,i,...]-r[:,j,...], axis=0)
    return cinetica + potencial


def momento_lineal(v):
    return np.sum(v, axis=1)


def centro_masa(r):
    return np.mean(r, axis=1)


def momento_angular(r, v):
    return np.sum(r[0,...]*v[1,...] - r[1,...]*v[0,...], axis=0)


def error_energia(r, v):
    e=energia_total(r,v)
    return np.abs((e-e[0])/e[0])


def error_retorno(r, v, r0=None, v0=None):
    """Norma euclidea del estado final menos el inicial; sin ajustar la fase."""
    if r0 is None: r0=r[:,:,0]
    if v0 is None: v0=v[:,:,0]
    return float(np.sqrt(np.sum((r[:,:,-1]-r0)**2)+np.sum((v[:,:,-1]-v0)**2)))


def separacion(r1, r2):
    """Separacion RMS espacial entre las posiciones de los tres cuerpos."""
    return np.sqrt(np.mean(np.sum((r1-r2)**2,axis=0),axis=0))
