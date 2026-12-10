# Proyecto final — Simulación gravitacional de los tres cuerpos

**Física Computacional (106018C), Universidad del Valle — 2026-II**  
**Integrantes:** Cristian Andrés Cárdenas Muñoz y Juan Manuel Rosero García.

## Objetivo y modelo

Reproducimos la solución periódica en forma de ocho para tres masas iguales, en dos dimensiones y unidades adimensionales (`G = m1 = m2 = m3 = 1`). Estudiamos la precisión y la conservación de las cantidades físicas al refinar el paso temporal, y el efecto de perturbaciones pequeñas en las velocidades iniciales. El núcleo computacional es **propio**: cálculo gravitacional y Runge–Kutta clásico de orden cuatro, escritos en Fortran; Python organiza las pruebas y produce las figuras.

Ecuaciones: `dr_i/dt = v_i`; `dv_i/dt = sum_{j != i} (r_j-r_i)/|r_j-r_i|^3`. No se incluye una ley de suavizado de colisiones. La energía es `E = sum_i |v_i|^2/2 - sum_{i<j} 1/|r_i-r_j|`.

**Referencia física:** A. Chenciner y R. Montgomery (2000), *A remarkable periodic solution of the three-body problem in the case of equal masses*, Annals of Mathematics 152, 881–901. Las condiciones iniciales (redondeadas en el documento de propuesta aprobado) están reproducidas en `configuracion.py`. Período de referencia `T = 6.3259139` unidades adimensionales. Las cifras iniciales limitadas provocan un error de cierre residual incluso con integración muy fina.

## Requisitos

- Python 3.10 o superior, NumPy y Matplotlib (versiones en `requirements.txt`).
- `gfortran` para compilar el código Fortran.
- `meson` y `ninja` para compilar la biblioteca de Python **F2PY** mediante NumPy moderno.
- Se recomienda Google Colab (ver `Proyecto_Final.ipynb`), Linux o WSL. En Windows sin compilador Fortran usa Colab.

## Reproducción desde cero (Linux / Google Colab)

```bash
cd Proyecto_Final
python -m pip install -r requirements.txt
bash compilar.sh
python ejecutar_todo.py --motor f2py
```

El script `compilar.sh` genera `motor_cli` y, si Meson está disponible, la extensión compilada `trescuerpos*.so`. Ambos motores utilizan el **mismo** archivo fuente `modulo_tres_cuerpos.f90`. El modo `--motor f2py` exige expresamente la biblioteca compilada, de modo que no puede pasar inadvertidamente al ejecutable nativo. Para comprobar solo el compilador Fortran, sin instalar Meson:

```bash
gfortran -O3 -std=f2008 modulo_tres_cuerpos.f90 motor_cli.f90 -o motor_cli
python ejecutar_todo.py --motor nativo
```

El comando genera `resultados/*.csv`, `resultados/resumen_resultados.json`, `resultados/verificacion.txt` y `figuras/01_...png` a `figuras/07_...png`. **No es necesario modificar valores o condiciones para obtener PASS.** Los resultados incluidos en el repositorio fueron producidos con el motor nativo de Fortran; ejecutar con F2PY los reproduce con el mismo integrador.

### Ejecutar solo una parte

```bash
python experimentos.py --motor f2py        # datos, cifras y figuras
python verificacion.py --motor f2py        # PASS/FAIL independiente
python simular.py --dt 0.001 --ciclos 1   # guarda .npz de una simulación
python demo.py --dt 0.002 --delta 0.001 --ciclos 2 --motor f2py
python animacion.py --motor f2py           # animación GIF para exposición
```

**En Colab:** abre el notebook `Proyecto_Final.ipynb` desde GitHub y ejecútalo de arriba abajo. La primera celda de preparación busca la carpeta del proyecto o clona el repositorio público y entra en `Proyecto_Final`. La segunda instala las herramientas necesarias; después compila y ejecuta obligatoriamente con F2PY.

## Inventario

| Archivo | Para qué sirve |
|---|---|
| `modulo_tres_cuerpos.f90` | Cálculo de aceleraciones, paso RK4, trayectoria y energía (Fortran propio). |
| `motor_cli.f90` | Entrada/salida binaria del **mismo** integrador para ejecución nativa. |
| `motor.py` | Interfaz Python: F2PY o motor nativo; validación de entradas. |
| `configuracion.py` | Condiciones iniciales aprobadas, constante T y pasos de integración. |
| `fisica.py` | Energía, momento, centro de masa y separación entre trayectorias. |
| `fourier.py` | FFT radix 2 programada en Python, sin llamar a `np.fft` para el análisis. |
| `simular.py` | Simulación parametrizada y guardado opcional de arreglos. |
| `experimentos.py` | Convergencia, energía, período con FFT y perturbaciones; produce datos. |
| `graficar.py` | Genera 7 figuras científicas con ejes y unidades adimensionales. |
| `verificacion.py` | 10 pruebas automáticas PASS/FAIL; prueba cruzada F2PY/nativo si es posible. |
| `ejecutar_todo.py` | Regenera resultados, figuras y pruebas de forma reproducible. |
| `demo.py` | Experimento en vivo cambiando el paso y la perturbación. |
| `animacion.py` | GIF opcional para apoyar la exposición. |
| `compilar.sh` | Compila el núcleo nativo y, con Meson, la biblioteca F2PY. |
| `Proyecto_Final.ipynb` | Ruta de ejecución y visualización en Google Colab. |
| `resultados/` y `figuras/` | Datos y gráficos obtenidos; no se inventan cifras. |

## Interpretación y límites del cálculo

1. **Convergencia RK4:** se estudian los cinco pasos pedidos en la propuesta (`0.01`, `0.005`, `0.001`, `0.0005`, `0.0001`), junto con pasos mayores necesarios para medir un orden aproximadamente 4 sin quedar dominados por errores de redondeo. La referencia de comparación usa `dt≈0.00005`, **con exactamente las mismas condiciones iniciales truncadas**. El ajuste del orden se hace en el tramo donde predomina el error de truncamiento, no en los puntos saturados de precisión.
2. **Conservación:** el integrador no conserva exactamente la energía a cualquier paso. Se mide el error relativo; un error pequeño en energía tampoco demuestra por sí solo que la trayectoria sea correcta. También se verifican el momento lineal, angular, el centro de masa y el retorno orbital.
3. **Período con Fourier:** la FFT radix 2 propia localiza el primer máximo local prominente del espectro (al menos el 15 % de la amplitud máxima), sin usar el período de referencia para seleccionarlo. La comparación con la literatura es una **verificación posterior**, no parte del cálculo. El retorno orbital aporta una comprobación independiente. La interpolación parabólica mejora la localización del pico.
4. **Perturbaciones:** las velocidades iniciales se modifican en sentidos opuestos (`v1x+=delta`, `v2x-=delta`); eso mantiene el momento lineal inicial. Una separación creciente no demuestra por sí sola caos ni un exponente de Lyapunov positivo.
5. **Singularidad gravitacional:** no se modelan colisiones entre masas puntuales. La simulación está restringida a estados separados, y Python rechaza entradas iniciales degeneradas.

## Bibliografía esencial

- Chenciner, A. & Montgomery, R. (2000). *A remarkable periodic solution of the three-body problem in the case of equal masses*. Annals of Mathematics, **152**, 881–901.
- Landau, R. H., Páez, M. J. & Bordeianu, C. C. (2024). *Computational Physics: Problem Solving with Python*, 4.ª ed., Wiley-VCH; secciones de Runge–Kutta y transformada de Fourier.
- C. Pinilla, *Física Computacional*, material de clases de las semanas 7, 9, 10, 11a y 11b (Universidad del Valle, 2026-II).

## Uso ético de herramientas de IA

Se utilizó ChatGPT como herramienta de apoyo para organizar el código, proponer verificaciones, revisar resultados y redactar documentación. **La autoría, supervisión de los resultados y capacidad de explicar las decisiones numéricas son responsabilidad de los integrantes.** Declarar con precisión las herramientas realmente utilizadas al elaborar el informe final y en la sustentación.

**Nota:** el informe científico de 6–10 páginas, su fuente `.tex` y el PDF se incorporarán al terminar la fase experimental. No forman parte de esta versión de código, por solicitud expresa de los integrantes.
