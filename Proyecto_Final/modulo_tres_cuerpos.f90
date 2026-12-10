! Proyecto final de Fisica Computacional: problema gravitacional de tres cuerpos.
! Cristian Andres Cardenas Munoz y Juan Manuel Rosero Garcia (2026-II).
! Nucleo numerico propio: gravitacion de Newton y Runge-Kutta clasico de orden 4.
! Unidades adimensionales: G=m1=m2=m3=1. Sin regularizacion de colisiones.
module tres_cuerpos
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan
    implicit none
    private
    public :: aceleraciones, paso_rk4, integrar, energia_total
contains
    subroutine aceleraciones(r, a)
        implicit none
        real(8), intent(in)  :: r(2,3)
        real(8), intent(out) :: a(2,3)
        real(8) :: dr(2), distancia2, factor
        integer :: i, j
        a = 0.0d0
        do i = 1, 3
            do j = 1, 3
                if (j == i) cycle
                dr = r(:,j) - r(:,i)
                distancia2 = sum(dr*dr)
                ! La simulacion corresponde a trayectorias sin colisiones.
                ! No se modifica la ley 1/r^2 para ocultar posibles singularidades.
                if (distancia2 <= 1.0d-28) then
                    ! La singularidad no debe ocultarse haciendo la fuerza cero.
                    ! NaN se detecta en motor.py; no se usa STOP dentro de F2PY.
                    a = ieee_value(0.0d0, ieee_quiet_nan)
                    return
                end if
                factor = 1.0d0/(distancia2*sqrt(distancia2))
                a(:,i) = a(:,i) + dr*factor
            end do
        end do
    end subroutine aceleraciones

    subroutine paso_rk4(r, v, h, rn, vn)
        implicit none
        real(8), intent(in)  :: r(2,3), v(2,3), h
        real(8), intent(out) :: rn(2,3), vn(2,3)
        real(8) :: k1r(2,3),k2r(2,3),k3r(2,3),k4r(2,3)
        real(8) :: k1v(2,3),k2v(2,3),k3v(2,3),k4v(2,3)
        k1r = v
        call aceleraciones(r, k1v)
        k2r = v + 0.5d0*h*k1v
        call aceleraciones(r + 0.5d0*h*k1r, k2v)
        k3r = v + 0.5d0*h*k2v
        call aceleraciones(r + 0.5d0*h*k2r, k3v)
        k4r = v + h*k3v
        call aceleraciones(r + h*k3r, k4v)
        rn = r + (h/6.0d0)*(k1r + 2.0d0*k2r + 2.0d0*k3r + k4r)
        vn = v + (h/6.0d0)*(k1v + 2.0d0*k2v + 2.0d0*k3v + k4v)
    end subroutine paso_rk4

    subroutine integrar(n, h, r0, v0, r_hist, v_hist)
        implicit none
        integer, intent(in) :: n
        real(8), intent(in) :: h, r0(2,3), v0(2,3)
        real(8), intent(out) :: r_hist(2,3,n+1), v_hist(2,3,n+1)
        integer :: k
        r_hist(:,:,1) = r0
        v_hist(:,:,1) = v0
        do k = 1, n
            call paso_rk4(r_hist(:,:,k), v_hist(:,:,k), h, &
                          r_hist(:,:,k+1), v_hist(:,:,k+1))
        end do
    end subroutine integrar

    function energia_total(r, v) result(e)
        implicit none
        real(8), intent(in) :: r(2,3), v(2,3)
        real(8) :: e, dif(2)
        integer :: i, j
        e = 0.5d0*sum(v*v)
        do i = 1, 2
            do j = i+1, 3
                dif = r(:,i) - r(:,j)
                e = e - 1.0d0/sqrt(sum(dif*dif))
            end do
        end do
    end function energia_total
end module tres_cuerpos
