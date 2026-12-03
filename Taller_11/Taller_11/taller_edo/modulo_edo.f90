! ==============================================================
! Fisica Computacional (106018C) - Taller 11
! Modulo: edo        Biblioteca F2PY: edof
! Problema: velocidad en caida con arrastre cuadratico del aire
!           dv/dt = g * (1 - (v/vt)**2)
! Integrantes: ejercicio individual de Cristian Andres Cardenas Munoz
!
! Todas las velocidades se expresan en m/s y los tiempos en s.
! El nucleo usa exclusivamente Euler, RK2 y RK4 implementados aqui:
! no se utiliza la solucion analitica para avanzar la solucion.
! Se evitan STOP e impresiones porque la biblioteca la llama Python.
! ============================================================== 
module edo
  implicit none
  real(8), parameter :: g = 9.81d0     ! aceleracion de la gravedad [m/s^2]
  real(8), parameter :: vt = 50.0d0    ! velocidad terminal [m/s]
contains

  ! -------------------------------------------------------------
  ! f: aceleracion (pendiente) en el instante t y velocidad v.
  ! Para este modelo la aceleracion no depende explicitamente de t.
  ! -------------------------------------------------------------
  function f(t, v) result(aceleracion)
    real(8), intent(in) :: t, v
    real(8) :: aceleracion
    aceleracion = g * (1.0d0 - (v/vt)**2)
  end function f

  ! -------------------------------------------------------------
  ! paso: calcula una unica actualizacion desde (t,v) hasta t+h.
  ! metodo=1: Euler (una evaluacion de f)
  ! metodo=2: RK2 de punto medio (dos evaluaciones)
  ! metodo=3: RK4 clasico (cuatro evaluaciones)
  ! Cada etapa se evalua con el tiempo y la velocidad que le toca.
  ! -------------------------------------------------------------
  function paso(metodo, t, v, h) result(v_nueva)
    integer, intent(in) :: metodo
    real(8), intent(in) :: t, v, h
    real(8) :: v_nueva, k1, k2, k3, k4

    select case (metodo)
    case (1)
      ! Euler: pendiente del extremo izquierdo
      k1 = f(t, v)
      v_nueva = v + h*k1

    case (2)
      ! RK2: estimar el punto medio con medio paso de Euler
      k1 = f(t, v)
      k2 = f(t + h/2.0d0, v + (h/2.0d0)*k1)
      v_nueva = v + h*k2

    case (3)
      ! RK4: pendientes de inicio, dos puntos medios y final
      k1 = f(t, v)
      k2 = f(t + h/2.0d0, v + (h/2.0d0)*k1)
      k3 = f(t + h/2.0d0, v + (h/2.0d0)*k2)
      k4 = f(t + h, v + h*k3)
      v_nueva = v + (h/6.0d0)*(k1 + 2.0d0*k2 + 2.0d0*k3 + k4)

    case default
      ! Ante un identificador invalido, no abortar el interprete.
      ! Las llamadas evaluadas por el profesor usan 1, 2 o 3.
      v_nueva = v
    end select
  end function paso

  ! -------------------------------------------------------------
  ! resolver: genera n+1 muestras a partir de v(0)=v0.
  ! Devuelve t y v, comenzando en el indice 1 de Fortran.
  ! F2PY convierte las salidas intent(out) en arreglos NumPy.
  ! Se avanza primero v y luego se utiliza el tiempo nuevo.
  ! -------------------------------------------------------------
  subroutine resolver(metodo, h, n, v0, t, v)
    integer, intent(in) :: metodo, n
    real(8), intent(in) :: h, v0
    real(8), intent(out) :: t(n+1), v(n+1)
    integer :: i

    t(1) = 0.0d0
    v(1) = v0
    do i = 1, n
      t(i+1) = t(i) + h
      v(i+1) = paso(metodo, t(i), v(i), h)
    end do
  end subroutine resolver
end module edo
