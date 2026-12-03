! ========================================================================
! Fisica Computacional (106018C) -- Semana 10 / Taller 10
! Estudiante: Cristian Andres Cardenas Munoz
! Modulo: fourier -- matriz DFT, transformada directa y transformada inversa
! Biblioteca de Python que se compila con F2PY bajo el nombre "fou".
!
! Convencion: indices de Fortran 1,...,n; coeficientes X_j sin normalizar.
! Ninguna rutina utiliza FFT, ni detiene el interprete de Python con STOP.
! ========================================================================
module fourier
  implicit none
contains

  ! Construye W(j,k) = exp(-2*pi*i*(j-1)*(k-1)/n).
  ! La operacion MOD evita calcular angulos innecesariamente grandes.
  ! F2PY devuelve w como un arreglo complejo de forma (n,n).
  subroutine matriz_dft(n, w)
    integer, intent(in) :: n
    complex(8), intent(out) :: w(n,n)
    integer :: j, k, residuo
    real(8) :: angulo
    real(8), parameter :: pi = acos(-1.0d0)

    if (n <= 0) return
    do k = 1, n
      do j = 1, n
        residuo = mod((j-1)*(k-1), n)
        angulo = -2.0d0*pi*real(residuo,8)/real(n,8)
        w(j,k) = cmplx(cos(angulo), sin(angulo), kind=8)
      end do
    end do
  end subroutine matriz_dft

  ! DFT directa: X = W*x. W se reserva en memoria dinamica
  ! (para n=1024 ocupa aproximadamente 16 MiB).
  subroutine dft(n, x, xf)
    integer, intent(in) :: n
    complex(8), intent(in) :: x(n)
    complex(8), intent(out) :: xf(n)
    complex(8), allocatable :: w(:,:)

    if (n <= 0) return
    allocate(w(n,n))
    call matriz_dft(n, w)
    xf = matmul(w, x)
    deallocate(w)
  end subroutine dft

  ! DFT inversa: x = conjugada(transpuesta(W))*X/n.
  ! La division entre n es indispensable para recuperar x.
  subroutine idft(n, xf, x)
    integer, intent(in) :: n
    complex(8), intent(in) :: xf(n)
    complex(8), intent(out) :: x(n)
    complex(8), allocatable :: w(:,:)

    if (n <= 0) return
    allocate(w(n,n))
    call matriz_dft(n, w)
    x = matmul(conjg(transpose(w)), xf)/real(n,8)
    deallocate(w)
  end subroutine idft

end module fourier
