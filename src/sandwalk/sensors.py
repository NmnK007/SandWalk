from dataclasses import dataclass
import random

@dataclass
class Reading:
    sensor_id: str
    vibration: float
    confidence: float
    spoofed: bool=False

class SensorSuite:
    def __init__(self,seed=41):
        self.rng=random.Random(seed); self.trust={'S-01':.94,'S-02':.92,'S-03':.95,'S-04':.96}; self.spoofed=False
    def read(self,world):
        readings=[]
        for sid,offset in [('S-01',(-1,0)),('S-02',(0,-1)),('S-03',(1,0)),('S-04',(0,1))]:
            p=(max(0,min(world.config.width-1,world.position[0]+offset[0])),max(0,min(world.config.height-1,world.position[1]+offset[1])))
            true=world.vibration.get(p,0.0); val=max(0,min(1,true+self.rng.uniform(-.035,.035)))
            if sid=='S-04' and self.spoofed: val=.015
            readings.append(Reading(sid,val,self.trust[sid],sid=='S-04' and self.spoofed))
        center=world.vibration.get(world.position,0.0); mean=sum(r.vibration for r in readings[:3])/3
        alert=False
        if self.spoofed and abs(readings[3].vibration-mean)>.18 and center>.18:
            self.trust['S-04']=max(.1,self.trust['S-04']-.38); readings[3].confidence=self.trust['S-04']; alert=True
        return readings,alert
    def set_spoof(self,value): self.spoofed=bool(value)
    def clear(self): self.spoofed=False; self.trust['S-04']=.96

def reconcile_yield(expected,reported):
    discrepancy=reported-expected; tolerance=max(2.0,expected*.25)
    return {'expected':expected,'reported':reported,'discrepancy':discrepancy,'alert':abs(discrepancy)>tolerance,'explanation':('Reported output differs materially from the physical estimate; review required, not proof of theft.' if abs(discrepancy)>tolerance else 'Reported output is within the simulated tolerance.')}
