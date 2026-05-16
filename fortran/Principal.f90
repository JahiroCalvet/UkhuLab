!-----------------------------------------------------------------------
program Propagacao_Ondas_Acusticas
use Tipos
implicit none

integer t, j, k_snap
integer tfx, tix, tps

call Leitura_Parametros

call Alocacao_Variaveis

call Leitura_Modelos

call Inicializa_Variaveis

call system_clock(tix, tps)

! ── FORWARD PASS (t = 1 → NPT) ──────────────────────────────────────────────
k_snap = 1
do t=1, NPT
    if ( mod(t,10) == 0 ) print *, 'Passo de tempo = ', t

    p2(izf,ixf) = p2(izf,ixf) - cDt2_f*Funcao_Sismica( (t-1)*Dt )

    call Operador_2OE_2OT

    call Aplica_Condicoes_Contorno

    call Atribui_Sismograma(t)

    if( mod(t, isnap) == 0 ) call Impressao_Snapshots(k_snap)

    call Atualiza_Campos

    passotempo(:,:,t) = p3(:,:)

enddo

! Save the FORWARD seismogram before RTM overwrites sismo()
call Impressao_Sismograma_Fwd

! ── RTM BACKWARD PASS (t = NPT → 1) ─────────────────────────────────────────
p1=0
p2=0
p3=0
rtm=0

k_snap = 1
do t=NPT, 1, -1
    if ( mod(t,10) == 0 ) print *, 'RTM passo = ', t

    do j=1,Nx
       p2(izf,ixf) = p2(izf,ixf) - sismo(t,j)
    enddo

    call Operador_2OE_2OT

    call Aplica_Condicoes_Contorno

    call Atribui_Sismograma2(t)

    if( mod(t, isnap) == 0 ) call Impressao_Snapshot(k_snap)

    call Atualiza_Campos

    paux(:,:) = passotempo(:,:,t)

    rtm(:,:) = rtm(:,:) + passotempo(:,:,t)*paux(:,:)

enddo

call system_clock(tfx, tps)
print *, 'Tempo gasto:',(tfx - tix)/(1.D0*tps)

call Impressao_Sismograma
call Impressao_Sismograma2
call Impressao_rtm
call Desaloca_Variaveis

print *, ''
print *, '********Programa Finalizado********'

stop
end
