import math,numpy as np,contextlib,io,sys
with contextlib.redirect_stdout(io.StringIO()):
    from heat import *
import heat
A=.045*.0533
def sink(Ta,v,P,L=.07,W=.05,nf=9,hf=.006,tf=.0012):
    Ap=L*W;Af=2*nf*L*hf;T=Ta+20.
    for _ in range(200):
        d=max(T-Ta,.5);hn=.6*1.32*(d/(L/4))**.25*.6;hz=.664*.027/L*math.sqrt(v*L/1.65e-5)*.89 if v>0 else 0
        h=(hn**3+hz**3)**(1/3);hr=.85*5.67e-8*((T+273)**2+(Ta+273)**2)*(T+Ta+546)
        m=math.sqrt(2*h/(180*tf));eta=math.tanh(m*hf)/(m*hf);fill=.55 if v<1 else .8
        G=h*(Ap+Af*eta*fill)+hr*(Ap+2*L*hf);T=.7*T+.3*(Ta+P/G)
    return T,1/G
xs=(np.arange(W_)+.5)*H-22.5;ys=(np.arange(H_)+.5)*H-22.5
X,Y=np.meshgrid(xs,ys)
# does the thermal grid use the same y as the board? (grid -22.5..31, centre offset)
yo=(ys[0]+ys[-1])/2
FET=[(sx*16.1,y+yo) for sx in(-1,1) for y in(-13.8,-9.9,-6.1,-2.2,1.6,5.5)]
def pad(k,t,centre=True):
    g=np.zeros_like(X)
    side=(abs(X)>9.5)&(abs(X)<18.3)&(Y>yo-16)&(Y<yo+7.8)
    g[side]=1/((1.0e-3+t)/k+1e-5)           # pad down to the board and shunts
    for x,y in FET:g[(abs(X-x)<1.7)&(abs(Y-y)<1.7)]=1/(20*10.9e-6+t/k+1e-5)   # through the MOSFET case, about 20 C/W
    if centre:
        c=(abs(X)<8.5)&(Y>yo-19)&(Y<yo+15);g[c]=1/((1.8e-3+t)/k+1e-5)
    return g
def hplate(v,L=.05):return .664*.027/L*math.sqrt(v*L/1.65e-5)*.89 if v>0 else 0
def case(Ibs,m,Ta,v,vc,k=3.,t=.8e-3,plate=True,centre=True,extra=1.):
    Q,mm,cu=build(Ibs,m,70e-6);P=Q.sum()
    flow=vc*450e-6*1200;Tc=Ta+(min(P*.4/flow,12) if flow>0 else 12)
    ht=5+hplate(vc)
    if not plate:
        hb=5+hplate(vc);T=therm(Q,ht,hb,70e-6,Tc);return P,0,0,T.max()
    g=pad(k,t,centre);hb=(g+1e-3).ravel()
    R=therm(Q,ht,hb,70e-6,0.)              # surroundings both 0
    U=therm(np.zeros_like(Q)+0.,ht,hb,70e-6,0.)
    Q1=np.zeros_like(Q);Q1[0]=ht*(H*1e-3)**2;B=therm(Q1,ht,hb,70e-6,0.)   # share of the channel air temperature
    Ps=P*.7
    for _ in range(40):
        Ts,_r=sink(Ta,v,Ps+extra)
        T=R+B*Tc+(1-B)*Ts;Ps=.5*Ps+.5*float((g*(H*1e-3)**2*(T[-1]-Ts)).sum())
    return P,Ps,Ts,T.max()
E_=lambda a:{k:a for k in(1,2,3,4)}
S_=(('hover',E_(3.),.55,(1,2.)),('cruise 24 A',E_(6.),.7,(5,4.)),('45 A climb',E_(11.25),.85,(3,4.)),('45 A fast',E_(11.25),.85,(10,6.)))
if __name__=='__main__':
    for kn,kw in(('k3 pad, centre too',dict()),('k6 pad, centre too',dict(k=6.)),('k3 sides only',dict(centre=False))):
        print('\n'+kn)
        for nm,Ib,m,(v,vc) in S_:
            for tag,vv,cc,pl in(('channel only',v,vc,False),('plate only',v,0,True),('both',v,vc,True)):
                if tag=='channel only' and kn!='k3 pad, centre too':continue
                P,Ps,Ts,T=case(Ib,m,30,vv,cc,plate=pl,**kw);print(f'{nm:12s} {tag:13s} heat {P:4.1f} to plate {Ps:4.1f} plate {Ts:4.0f} hottest {T:4.0f}')
    print('\nhover, no wind at belly, no channel',[round(x,1) for x in case(E_(3.),.55,30,0,0)])
    print('hover, no belly wind, channel 1 m/s',[round(x,1) for x in case(E_(3.),.55,30,0,1.)])
    print('hover, belly .5, channel 1',[round(x,1) for x in case(E_(3.),.55,30,.5,1.)])
    print('ground idle armed still',[round(x,1) for x in case(E_(.55),.15,30,0,0)])
    print('ground disarmed still',[round(x,1) for x in case(E_(.001),.5,30,0,0)])
