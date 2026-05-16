
Module Tipos
implicit none

integer Nx, Nz
real*4 dx, dz, h

integer NPT
real*4 dt

integer ixf, izf
character*50 arq_vel, arq_ro
real*4 Pi, fcorte, Amp, fc, tc
real*4, allocatable :: modelo_vel(:,:)
real*4, allocatable :: passotempo(:,:,:)
real*4, allocatable :: rtm(:,:)
real*4, allocatable :: paux(:,:)
real*4, allocatable :: p1(:,:), p2(:,:), p3(:,:)
real*4, allocatable :: sismo(:,:)
integer isnap
integer plataforma, TamRec

real*4 c_hom
real*4 dt2
real*4 cDt2_f

contains

!-----------------------------------------------------------------------
subroutine Leitura_Parametros
implicit none

integer idarq, i, j
character*40 arq_parametros

print *, 'Entre com o arquivo de parametros'
read(*,*) arq_parametros

idarq = 12
open(idarq, file=arq_parametros)
read(idarq, *) plataforma
read(idarq, *) Nx, Nz
read(idarq, *) dx, dz

read(idarq, *) arq_vel, c_hom

read(idarq, *) NPT
read(idarq, *) dt

read(idarq, *) Amp, fcorte
read(idarq, *) ixf, izf

read(idarq, *) isnap

close(idarq)

if (plataforma == 0) then
    TamRec=1
else
    TamRec=4
endif

end subroutine
!-----------------------------------------------------------------------
 subroutine Leitura_Modelos
 implicit none

 integer idarq, i, j

 print *, 'Lendo modelos...'

 idarq = 12
 if (arq_vel /= '0')then
     open(idarq,file=arq_vel,status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*Nz)
     read(idarq,rec=1) ((modelo_vel(i,j),i=1,Nz),j=1,Nx)
     close(idarq)
 else
    modelo_vel = c_hom
 endif

 end subroutine
  !-----------------------------------------------------------------------
 subroutine Inicializa_Variaveis
 implicit none

 integer i

 pi = 4.0*atan(1.0)

 tc = 2*sqrt(pi)/fcorte
 fc = fcorte/(3.*sqrt(pi))

 dt2 = dt*dt

 h = dx

 cDt2_f = (modelo_vel(izf,ixf) * dt)**2

 end subroutine
 !-----------------------------------------------------------------------
 real*4 function Funcao_Sismica(td) !Derivada 2a da Gaussiana
 implicit none

 real*4 td !tempo real defasado
 real*4 aux

 td = td - tc

 aux = pi*(pi*fc*td)**2
 Funcao_Sismica = Amp*(1.0 - 2.0*aux)*exp(-aux)

 end function

  !-----------------------------------------------------------------------
 subroutine Operador_2OE_2OT
 implicit none

 integer i, j

 !2a ordem de aproximacao no espaco e no tempo
 do j=2,Nx-1
    do i=2,Nz-1
       p3(i,j) = (modelo_vel(i,j)*Dt/h)**2*  &
                 (  p2(i+1,j)+p2(i,j+1)-4*p2(i,j)+p2(i-1,j)+p2(i,j-1) )  &
                 +  2*p2(i,j)  -  p1(i,j)
    enddo
 enddo

 end subroutine
 !-----------------------------------------------------------------------
 subroutine Aplica_Condicoes_Contorno
 implicit none

 integer i, j

!      Superior !CC Dirichlet
       do j=2,Nx-1
         p3(1,j)=0.0
       enddo

!      Inferior NRBC
       do j=2,Nx-1
         p3(Nz,j)=p2(Nz,j)-(Dt*modelo_vel(Nz,j)/h)*(p2(Nz,j)-p2(Nz-1,j))
       enddo

!      Direita NRBC
       do i=1,Nz
         p3(i,Nx)=p2(i,Nx)-(Dt*modelo_vel(i,Nx)/h)*(p2(i,Nx)-p2(i,Nx-1))
       enddo

!      Esquerda NRBC
       do i=1,Nz
         p3(i,1)=p2(i,1)+(Dt*modelo_vel(i,1)/h)*(p2(i,2)-p2(i,1))
       enddo

 end subroutine
!-----------------------------------------------------------------------
! Snapshots 1, npt
!-----------------------------------------------------------------------
 subroutine Impressao_Snapshots(contador)
 implicit none

 integer idsnap, contador
 character*40 arq_snap
 character*5 strsnap
 integer i, j

 print *, 'Imprimindo Snapshot ', contador

 idsnap = 13

 write(strsnap, '(i5.5)') contador

 arq_snap = 'Snapshot_'//strsnap//'.bin'

 open (idsnap,file=arq_snap,status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*Nz)
 write(idsnap,rec=1) ((p3(i,j),i=1,Nz),j=1,Nx)
 close(idsnap)

 contador =contador + 1

 end subroutine



!-----------------------------------------------------------------------
! Snapshots npt, 1
!-----------------------------------------------------------------------
 subroutine Impressao_Snapshot(contador)
 implicit none

 integer idsnap, contador
 character*40 arq_snap
 character*5 strsnap
 integer i, j

 print *, 'Imprimindo Snapshot ', contador

 idsnap = 13

 write(strsnap, '(i5.5)') contador

 arq_snap = 'npt_'//strsnap//'.bin'

 open (idsnap,file=arq_snap,status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*Nz)
 write(idsnap,rec=1) ((paux(i,j),i=1,Nz),j=1,Nx)
 close(idsnap)

 contador =contador + 1

 end subroutine


 !-----------------------------------------------------------------------
 subroutine Atribui_Sismograma(t)
 implicit none

 integer j, t

 do j=1,Nx
   sismo(t,j)=p3(2,j)
 enddo

 end subroutine

  !-----------------------------------------------------------------------
 subroutine Atribui_Sismograma2(t)
 implicit none

 integer j, t

 do j=1,Nx
   sismo(t,j)=p3(2,j)
 enddo

 end subroutine

!-----------------------------------------------------------------------
! Forward seismogram — saved BEFORE RTM backward pass overwrites sismo
!-----------------------------------------------------------------------
 subroutine Impressao_Sismograma_Fwd
 implicit none
 integer idsismo, i, j
 idsismo = 14
 open (idsismo,file='sismo_fwd.bin',status="unknown",access="direct", &
       form="unformatted",recl=TamRec*Nx*NPT)
 write(idsismo,rec=1) ((sismo(i,j),i=1,NPT),j=1,Nx)
 close(idsismo)
 end subroutine


  !-----------------------------------------------------------------------
  ! Sismos 1,npt
  !-----------------------------------------------------------------------
 subroutine Impressao_Sismograma
 implicit none

 integer idsismo
 integer i, j

 idsismo = 13
 open (idsismo,file='sismo.bin',status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*NPT)
 write(idsismo,rec=1) ((sismo(i,j),i=1,NPT),j=1,Nx)
 close(idsismo)

 end subroutine

  !-----------------------------------------------------------------------
  ! Sismos npt,1
  !-----------------------------------------------------------------------
 subroutine Impressao_Sismograma2
 implicit none

 integer idsismo
 integer i, j

 idsismo = 13
 open (idsismo,file='sismoss.bin',status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*NPT)
 write(idsismo,rec=1) ((sismo(i,j),i=1,NPT),j=1,Nx)
 close(idsismo)

 end subroutine



  !-----------------------------------------------------------------------
 subroutine Atualiza_Campos
 implicit none

 p1 = p2 !t   -> t-1
 p2 = p3 !t+1 -> t

 end subroutine


!-----------------------------------------------------------------------
 subroutine Impressao_rtm
 implicit none

 integer idsismo
 integer i, j

 idsismo = 13
 open (idsismo,file='rtm.bin',status="unknown",access="direct",form="unformatted",recl=TamRec*Nx*Nz)
 write(idsismo,rec=1) ((rtm(i,j),i=1,Nz),j=1,Nx)
 close(idsismo)

 end subroutine


!-----------------------------------------------------------------------
 subroutine Alocacao_Variaveis
 implicit none

 integer erro

 print *, 'Alocando variaveis...'

 allocate(p1(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p1'
    call Desaloca_Variaveis
 else
    p1 = 0.0
 endif

 allocate(p2(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p2'
    call Desaloca_Variaveis
 else
    p2 = 0.0
 endif

 allocate(p3(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p3'
    call Desaloca_Variaveis
 else
    p3 = 0.0
 endif

 allocate(sismo(NPT, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz sismo'
    call Desaloca_Variaveis
 else
    sismo = 0.0
 endif

 allocate(modelo_vel(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz modelo_vel'
    call Desaloca_Variaveis
 else
    modelo_vel = 0.0
 endif

allocate(passotempo(Nz, Nx,NPT), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p1'
    call Desaloca_Variaveis
 else
    passotempo = 0.0
 endif

allocate(rtm(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p1'
    call Desaloca_Variaveis
 else
    rtm = 0.0
 endif

allocate(paux(Nz, Nx), stat=erro)
 if (erro /= 0) then
    print *, 'Erro de alocacao da matriz p1'
    call Desaloca_Variaveis
 else
    paux = 0.0
 endif


 end subroutine
!-----------------------------------------------------------------------
 subroutine Desaloca_Variaveis
 implicit none

 print *, 'Desalocando variaveis...'

 if (allocated(p1)) deallocate(p1)
 if (allocated(p2)) deallocate(p2)
 if (allocated(p3)) deallocate(p3)
 if (allocated(sismo)) deallocate(sismo)
 if (allocated(modelo_vel)) deallocate(modelo_vel)
 if (allocated(passotempo)) deallocate(passotempo)
 if (allocated(rtm)) deallocate(rtm)
 if (allocated(paux)) deallocate(paux)

 end subroutine

end module
