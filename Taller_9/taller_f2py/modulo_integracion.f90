! ================================================================
! Física Computacional (106018C) - Semana 9 / Taller 10 del material
! Entrega en Moodle: Homework 9 - Librería F2PY
! Integración numérica propia con las reglas compuestas de
! trapecio y Simpson, invocadas desde Python mediante F2PY.
!
! Cada subrutina recibe un arreglo y de n valores, espaciados
! uniformemente con separación h, y entrega la integral en s.
! No se usa STOP porque este módulo será llamado desde Python.
! ================================================================
module integracion
  implicit none
contains

  ! --------------------------------------------------------------
  ! Trapecio compuesto: exacto para funciones lineales.
  ! El extremo inicial y el final pesan la mitad.
  ! F2PY infiere n a partir de la longitud del arreglo y.
  ! --------------------------------------------------------------
  subroutine trapecio(n, y, h, s)
    integer, intent(in) :: n
    real(8), intent(in) :: y(n), h
    real(8), intent(out) :: s
    integer :: i
    real(8) :: suma

    s = 0.0d0
    if (n < 2 .or. h <= 0.0d0) return

    suma = 0.5d0 * (y(1) + y(n))
    do i = 2, n-1
      suma = suma + y(i)
    end do
    s = h * suma
  end subroutine trapecio

  ! --------------------------------------------------------------
  ! Simpson compuesto: exacto para polinomios hasta grado 3.
  ! Requiere un número impar de muestras (n-1 intervalos pares).
  ! Pesos interiores: 4, 2, 4, 2, ..., 4.
  ! --------------------------------------------------------------
  subroutine simpson(n, y, h, s)
    integer, intent(in) :: n
    real(8), intent(in) :: y(n), h
    real(8), intent(out) :: s
    integer :: i
    real(8) :: suma

    s = 0.0d0
    if (n < 3 .or. mod(n, 2) == 0 .or. h <= 0.0d0) return

    suma = y(1) + y(n)
    do i = 2, n-1
      if (mod(i, 2) == 0) then
        suma = suma + 4.0d0*y(i)
      else
        suma = suma + 2.0d0*y(i)
      end if
    end do
    s = (h / 3.0d0) * suma
  end subroutine simpson

end module integracion
