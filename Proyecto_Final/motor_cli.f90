! Motor alternativo nativo: hace posible ejecutar todo con gfortran,
! incluso si no esta disponible el sistema de construccion de F2PY.
! Lee 12 condiciones iniciales de un texto y guarda r,v en stream binario.
program motor_cli
    use tres_cuerpos
    implicit none
    integer :: n, k, iu, ou, stat
    real(8) :: h, r(2,3), v(2,3), rn(2,3), vn(2,3)
    character(len=1024) :: argumento, iniciales, salida
    call get_command_argument(1, argumento)
    read(argumento,*,iostat=stat) n
    if (stat /= 0 .or. n < 1) error stop 'Numero de pasos invalido'
    call get_command_argument(2, argumento)
    read(argumento,*,iostat=stat) h
    if (stat /= 0 .or. h <= 0) error stop 'Paso temporal invalido'
    call get_command_argument(3, iniciales)
    call get_command_argument(4, salida)
    open(newunit=iu,file=trim(iniciales),status='old',action='read',iostat=stat)
    if (stat /= 0) error stop 'No se pudo leer el archivo de condiciones iniciales'
    read(iu,*,iostat=stat) r, v
    close(iu)
    if (stat /= 0) error stop 'Se esperaban 12 datos iniciales'
    open(newunit=ou,file=trim(salida),access='stream',form='unformatted', &
        status='replace',action='write',iostat=stat)
    if (stat /= 0) error stop 'No se pudo crear el archivo binario'
    write(ou) r,v
    do k = 1, n
        call paso_rk4(r,v,h,rn,vn)
        r=rn
        v=vn
        write(ou) r,v
    end do
    close(ou)
end program motor_cli
