#!/usr/bin/env bash
# Compila el motor nativo (obligatorio) y el enlace F2PY (cuando haya Meson).
set -euo pipefail
cd "$(dirname "$0")"
echo "[1/2] Compilando motor nativo con gfortran..."
gfortran -O3 -std=f2008 -ffree-line-length-none -Wall -Wextra -fcheck=bounds \
  modulo_tres_cuerpos.f90 motor_cli.f90 -o motor_cli
echo "[2/2] Intentando construir la interfaz Python F2PY..."
if python -c 'import mesonbuild' >/dev/null 2>&1; then
  python -m numpy.f2py -c --backend meson -m trescuerpos modulo_tres_cuerpos.f90
  echo 'F2PY compilado correctamente.'
else
  echo 'Meson no esta instalado. Motor nativo disponible.'
  echo 'En Colab: %pip -q install meson ninja; !python -m numpy.f2py -c --backend meson -m trescuerpos modulo_tres_cuerpos.f90'
fi
