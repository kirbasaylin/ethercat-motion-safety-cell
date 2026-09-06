"""Two-axis time-based trajectory with first-order servo response and fault latch."""
from dataclasses import dataclass
from enum import Enum
import math, random

class State(str,Enum):
    DISABLED='DISABLED'; HOMING='HOMING'; READY='READY'; MOVE='MOVE'; FAULT='FAULT'

@dataclass
class Inputs:
    enable: bool=False
    home: bool=False
    move: bool=False
    reset: bool=False
    network_ok: bool=True
    encoder_ok: bool=True
    safety_ok: bool=True
    power_ok: bool=True

class MotionCell:
    def __init__(self, duration=1.0, tau=.02, following_limit=8.):
        if any(not math.isfinite(v) or v<=0 for v in (duration,tau,following_limit)):
            raise ValueError('Positive finite parameters required')
        self.duration=duration; self.tau=tau; self.following_limit=following_limit
        self.state=State.DISABLED; self.actual=[0.,0.]; self.command=[0.,0.]
        self.origin=[0.,0.]; self.target=[100.,50.]; self.elapsed=0.; self.time=0.
        self.homed=False; self.alarm=''; self.enabled=False; self._edges={}
    def step(self,i,dt=.001):
        if not math.isfinite(dt) or dt<=0: raise ValueError('Invalid period')
        edge={n:getattr(i,n) and not self._edges.get(n,False) for n in ('enable','home','move','reset')}
        self._edges={n:getattr(i,n) for n in edge}; self.time+=dt; self.enabled=False
        fault=next((name for name,ok in [('NETWORK',i.network_ok),('ENCODER',i.encoder_ok),
                    ('ESTOP',i.safety_ok),('BROWNOUT',i.power_ok)] if not ok),'')
        if fault:
            if self.state != State.FAULT: self.alarm=fault
            self.state=State.FAULT; self.homed=False
        if self.state == State.FAULT:
            # Zero-order hold is an abstraction, not coast/brake/STO physics.
            self.command=self.actual.copy()
            if not fault and edge['reset'] and not (i.enable or i.home or i.move):
                self.state=State.DISABLED; self.alarm=''
            return self.snapshot()
        if not i.enable:
            self.state=State.DISABLED; self.homed=False; self.command=self.actual.copy()
            return self.snapshot()
        self.enabled=True
        if self.state == State.DISABLED and edge['home']:
            self.state=State.HOMING; self.elapsed=0.; self.origin=self.actual.copy()
        elif self.state==State.READY and edge['move']:
            self.state=State.MOVE; self.elapsed=0.; self.origin=self.actual.copy()
        if self.state in (State.HOMING,State.MOVE):
            self.elapsed+=dt; u=min(1.,self.elapsed/self.duration)
            s=3*u*u-2*u*u*u
            goal=[0.,0.] if self.state==State.HOMING else self.target
            self.command=[o+(g-o)*s for o,g in zip(self.origin,goal)]
            alpha=1-math.exp(-dt/self.tau)
            self.actual=[a+alpha*(c-a) for a,c in zip(self.actual,self.command)]
            error=max(abs(c-a) for c,a in zip(self.command,self.actual))
            if error>self.following_limit:
                self.alarm='FOLLOWING_ERROR'; self.state=State.FAULT; self.homed=False; self.enabled=False
            elif u>=1 and max(abs(g-a) for g,a in zip(goal,self.actual))<.05:
                self.homed=True; self.state=State.READY
        return self.snapshot()
    def snapshot(self):
        return dict(time_s=round(self.time,9),state=self.state.value,enabled=self.enabled,
            homed=self.homed,x_command_mm=self.command[0],y_command_mm=self.command[1],
            x_actual_mm=self.actual[0],y_actual_mm=self.actual[1],
            following_error_mm=max(abs(c-a) for c,a in zip(self.command,self.actual)),alarm=self.alarm)

def scenario(fault=None,seed=4680):
    rng=random.Random(seed); c=MotionCell(); rows=[]
    for k in range(4500):
        kwargs={fault:False} if fault and 1600<=k<1650 else {}
        recovering=bool(fault)
        i=Inputs(enable=not (recovering and 1700<=k<1750),
            home=k==1 or (recovering and k==1751),
            move=k==1200 or (recovering and k==2850),reset=recovering and k==1720,**kwargs)
        dt=.001+rng.uniform(-.00001,.00001)
        row=c.step(i,dt); row['synthetic_period_us']=dt*1e6; rows.append(row)
    return rows
