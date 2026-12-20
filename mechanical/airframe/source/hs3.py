from hs2 import *
import hs2
s0=hs2.sink
for hf,nm in((.0088,'58x50 plate, 10 fins 8.8 mm'),):
    hs2.sink=lambda Ta,v,P,**k:s0(Ta,v,P,L=.058,W=.048,nf=10,hf=hf,tf=.0012)
    print(nm)
    for n,Ib,m,(v,vc) in (('hover expected',E_(3.),.55,(1,2.)),('hover poor air',E_(3.),.55,(.5,1.)),('hover none',E_(3.),.55,(0,0)),('cruise',E_(6.),.7,(5,3.)),('45 A climb',E_(11.25),.85,(3,3.)),('45 A fast',E_(11.25),.85,(10,4.)),('ground, motors idle',E_(.55),.15,(0,0)),('ground, motors off',E_(.001),.5,(0,0))):
        for Ta in(25,):
            r=case(Ib,m,Ta,v,vc);print(f'{n:20s} {r[0]:5.1f} W plate {r[2]:4.0f} hottest {r[3]:4.0f}  (40C day {r[3]+15:4.0f})')
