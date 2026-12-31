from dataclasses import dataclass, field
import random
import math
from .config import Config
from .risk import estimate

@dataclass
class Cell:
    x: int
    y: int
    blocked: bool = False
    spice: float = 0.0
    vibration: float = 0.0
    risk: float = 0.0

@dataclass
class World:
    config: Config
    cells: dict[tuple[int,int], Cell]
    start: tuple[int,int]
    target: tuple[int,int]
    worms: list[tuple[int,int]]
    position: tuple[int,int]
    water: float
    extracted: float = 0.0
    vibration: dict[tuple[int,int], float] = field(default_factory=dict)
    step_count: int = 0
    exposure: float = 0.0

    @classmethod
    def create(cls, config=Config()):
        rng=random.Random(config.seed); cells={}
        for y in range(config.height):
            for x in range(config.width):
                cells[x,y]=Cell(x,y, blocked=(rng.random()<.055 and x not in (1,config.width-2)), spice=(rng.uniform(5,24) if rng.random()<.22 else 0.0))
        start=(1,config.height//2); target=(config.width-2,config.height//2)
        cells[start].blocked=False; cells[target].blocked=False; cells[target].spice=max(cells[target].spice,18)
        worms=[(config.width//2,2),(config.width//2+1,config.height-3)]
        return cls(config,cells,start,target,worms,start,config.initial_water)

    def neighbors(self, p):
        x,y=p
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            c=self.cells.get(q)
            if c and not c.blocked: yield q

    def advance(self, destination):
        if destination not in self.neighbors(self.position): raise ValueError('Harvester must move to an adjacent traversable cell')
        if self.water + 1e-9 < self.config.move_water: raise ValueError('Insufficient water for movement')
        self.water-=self.config.move_water; self.position=destination; self.step_count+=1
        self.emit_vibration(destination, .32)
        self.decay_vibration(); self.update_risk()

    def harvest(self):
        if self.water + 1e-9 < self.config.harvest_water: raise ValueError('Insufficient water to harvest')
        c=self.cells[self.position]; amount=min(c.spice,self.config.harvest_rate)
        if amount<=0: return 0.0
        self.water-=self.config.harvest_water; c.spice-=amount; self.extracted+=amount
        self.emit_vibration(self.position,1.0); self.step_count+=1
        self.decay_vibration(); self.update_risk()
        return amount

    def emit_vibration(self, origin, strength):
        for p,c in self.cells.items():
            d=abs(p[0]-origin[0])+abs(p[1]-origin[1])
            if d<=4: self.vibration[p]=min(1.0,self.vibration.get(p,0)+strength/(1+d))

    def decay_vibration(self): self.vibration={p:v*.78 for p,v in self.vibration.items() if v*.78>.01}
    def update_risk(self):
        for p,c in self.cells.items():
            dist=min((abs(p[0]-w[0])+abs(p[1]-w[1]) for w in self.worms),default=99)
            c.vibration=self.vibration.get(p,0.0)
            c.risk=estimate(c.vibration,dist,self.step_count,p==self.position and c.vibration>.2)
        self.exposure=self.cells[self.position].risk
