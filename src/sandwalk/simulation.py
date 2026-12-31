from pathlib import Path
import uuid
from .world import World
from .config import Config
from .planner import plan
from .sensors import SensorSuite, reconcile_yield
from .ledger import Ledger

class Mission:
    def __init__(self, config=Config(), ledger_path=None):
        self.config=config
        self.world=World.create(config)
        self.sensors=SensorSuite(config.seed)
        self.ledger=Ledger(ledger_path)
        self.reported=0.0
        self.alerts=[]
        self.route=plan(self.world)
        self.ledger.append('mission_started', {'seed':config.seed,'route':self.route.route})

    def tick(self):
        if not self.route.goal:
            return 'No feasible route.'
        if self.world.position != self.route.goal:
            nxt=self.route.route[1]
            self.world.advance(nxt)
            event={'position':nxt,'water':round(self.world.water,2)}
            kind='movement'
        else:
            amount=self.world.harvest()
            self.reported += amount
            event={'amount':round(amount,2),'water':round(self.world.water,2)}
            kind='harvest'
        _,alert=self.sensors.read(self.world)
        if alert:
            msg='S-04 vibration reading conflicts with neighboring sensors and the physical prior.'
            self.alerts.append(msg)
            self.ledger.append('sensor_anomaly',{'sensor':'S-04','trust':self.sensors.trust['S-04']})
        self.ledger.append(kind,event)
        self.route=plan(self.world)
        return kind

    def spoof(self):
        self.sensors.set_spoof(True)
        self.ledger.append('sensor_spoof_enabled',{'sensor':'S-04'})
        self.sensors.read(self.world)

    def cut_water(self, amount):
        self.world.water=max(0.0,self.world.water-max(0,amount))
        self.ledger.append('water_cut',{'remaining':round(self.world.water,2)})
        self.route=plan(self.world)

    def report_adjustment(self, amount):
        self.reported=max(0.0,self.reported+amount)
        self.ledger.append('reported_yield_adjusted',{'adjustment':round(amount,2),'reported_total':round(self.reported,2)})

    def verification(self):
        return self.ledger.verify()

    def reset(self):
        return Mission(self.config,Path('data/events')/(uuid.uuid4().hex+'.jsonl'))

    def yield_check(self):
        return reconcile_yield(self.world.extracted,self.reported)
