"""Power model for the motor board: battery, wires, board, MOSFETs, motor and propeller.

Run: python power_model.py (needs numpy). Change the values at the top for another motor, battery or propeller.
Results and explanation: ../motor-board/POWER.md
"""
import numpy as np, math
g=9.80665; rad=math.pi/30
# ---- propeller, HQ 5x4.3x3, fitted to bench data (Emax ECO 2306, miniquadtestbench)
kT=1.56e-6                      # g per rpm^2
RP=np.array([4000,10275,17046,23283,28428]);KQ=np.array([2.6e-10,2.38e-10,1.83e-10,1.74e-10,1.73e-10])
kQ=lambda n:np.interp(n,RP,KQ)
# ---- motor Emax ECO II 2306 1700KV
KV=1700;RLL=74e-3;Rph=RLL/2*1.25    # copper 25 % up when warm (about 90 C)
LPH=10e-6;PP=7;lam=60/(2*math.pi)/KV/math.sqrt(3)     # V s per mechanical rad, phase peak
core=lambda n:11*(n/17000)**1.3
# ---- battery 4x Molicel P45B, plug and 0.2 m of 14 AWG
Rbat=4*15e-3+3e-3+1.2e-3+1.7e-3
Rbrd=(0.30+0.30+0.775+0.164+0.05+1.8*1.35/4)*1e-3     # shunt, copper, protection MOSFETs
F=24e3;Rds=1.8e-3*1.45;Vg=9.4
def gate(Rg,Rsrc,Rsnk,Vdrv=Vg):
    Ion=(Vdrv-2.6)/(Rg+1.3+Rsrc);Iof=2.6/(Rg+1.3+Rsnk);return 6e-9/Ion,6e-9/Iof,3.8e-9/Ion,3.8e-9/Iof
def fets(Iq,V,Rg=10):
    rms=Iq/math.sqrt(2);av=Iq*2/math.pi;ton,tof,_,_=gate(Rg,12,6)
    c=3*rms**2*Rds;s=3*(.5*V*av*(ton+tof)+(34e-9+40e-9)*V)*F;d=3*2*215e-9*F*.85*av;return c,s,d
def motor(n,V,L=LPH):
    w=n*rad;T=kQ(n)*n*n+core(n)/w;Iq=T/(1.5*lam);we=w*PP
    vq=w*lam+Iq*(Rph+Rds+1e-3*.5+.2e-3);vd=we*L*Iq;v=math.hypot(vq,vd)
    c,s,d=fets(Iq,V);cu=1.5*Iq**2*Rph;sh=1.5*Iq**2*1e-3*.5
    Pin=T*w+cu+c+s+d+sh+1.5*Iq**2*.2e-3+.1+.15
    return dict(n=n,T=T,Iq=Iq,v=v,m=v/(V/math.sqrt(3)),Pin=Pin,shaft=kQ(n)*n*n*w,cu=cu,core=core(n),c=c,s=s,d=d,sh=sh,phi=math.atan2(vd,vq),thr=kT*n*n)
AUX=6.0+9.0   # flight controller and video, W at 5 V side
def solve(n,ocv,L=LPH):
    V=ocv
    for _ in range(60):
        q=motor(n,V,L);I=(4*q['Pin']+AUX/.9+1.5)/V;V=.5*V+.5*(ocv-I*(Rbat+Rbrd))
        if V<6:return None
    q.update(V=V,I=I,Vb=ocv-I*Rbat);return q
def find(ocv,cond,L=LPH):
    best=None
    for n in range(3000,32000,50):
        q=solve(n,ocv,L)
        if q is None or not cond(q):break
        best=q
    return best
if __name__=='__main__':
    W=711
    OCV={'full':16.6,'half':14.8,'empty':13.0}
    nh=math.sqrt(W/4/kT)
    for k,o in OCV.items():
        print('\n==',k,'battery, open voltage',o)
        for nm,q in(('idle 4000',solve(4000,o)),('hover',solve(nh,o)),('cruise 24 A',find(o,lambda q:q['I']<=24)),('limit 45 A',find(o,lambda q:q['I']<=45 and q['m']<=.95)),('no current limit',find(o,lambda q:q['m']<=.95))):
            brd=4*(q['c']+q['s']+q['d']+q['sh']+.1)+q['I']**2*Rbrd+1.2
            print(f"{nm:17s} rpm {q['n']:6.0f} thrust {4*q['thr']:5.0f} g  Ibat {q['I']:5.1f} A  Vboard {q['V']:5.2f}  phase {q['Iq']:5.1f} A pk  mod {q['m']:.2f}  FETs/motor {q['c']+q['s']+q['d']:.2f} W (cond {q['c']:.2f} sw {q['s']:.2f} dead {q['d']:.2f})  board {brd:5.1f} W  motor loss {q['cu']+q['core']:.0f} W  battery loss {q['I']**2*Rbat:.0f} W  fe {q['n']/60*7:.0f} Hz")
    for L in(5e-6,15e-6):
        for k,o in OCV.items():
            q=find(o,lambda q:q['m']<=.95,L);print('L',L,k,'top speed',q['n'],'thrust',round(4*q['thr']),'I',round(q['I'],1))
    print('\ngate: Rg, case, t plateau on/off ns, dV/dt on/off V/ns')
    for Rg in(4.7,10,15,22):
        for nm,a,b,v in(('typical',12,6,9.4),('fast driver',6,3,9.6),('slow driver',22,10,9.2)):
            t=gate(Rg,a,b,v);print(Rg,nm,[round(x*1e9,1) for x in t[:2]],[round(V/x/1e9,2) for x,V in((t[2],16.8),(t[3],16.8))])
    for Rg in(4.7,10,15):print('FET loss per motor at Iq 25 A, 14 V',Rg,[round(x,2) for x in fets(25,14,Rg)])
