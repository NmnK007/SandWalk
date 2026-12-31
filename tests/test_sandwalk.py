import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import unittest
from src.sandwalk.config import Config
from src.sandwalk.world import World
from src.sandwalk.planner import plan
from src.sandwalk.risk import estimate
from src.sandwalk.sensors import SensorSuite,reconcile_yield
from src.sandwalk.ledger import Ledger
from src.sandwalk.simulation import Mission

class WorldTests(unittest.TestCase):
    def test_seeded_world_reproducible(self):
        a=World.create();b=World.create()
        self.assertEqual([(p,c.spice,c.blocked) for p,c in a.cells.items()],[(p,c.spice,c.blocked) for p,c in b.cells.items()])
    def test_move_consumes_water_and_changes_position(self):
        w=World.create();q=next(w.neighbors(w.position));before=w.water;w.advance(q)
        self.assertEqual(w.position,q);self.assertAlmostEqual(w.water,before-w.config.move_water)
    def test_harvest_consumes_water_and_spice(self):
        w=World.create();p=next(p for p,c in w.cells.items() if c.spice>0 and not c.blocked);w.position=p
        before=w.water; amount=w.harvest()
        self.assertGreater(amount,0);self.assertLess(w.water,before)

class PlannerTests(unittest.TestCase):
    def test_finds_feasible_route(self): self.assertTrue(plan(World.create()).route)
    def test_water_is_hard_constraint(self):
        w=World.create();w.water=1.0;p=plan(w)
        self.assertIsNone(p.goal);self.assertIn('water budget',p.reason)
    def test_avoids_blocked_cells(self):
        w=World.create();p=plan(w)
        self.assertTrue(all(not w.cells[q].blocked for q in p.route))

class RiskTests(unittest.TestCase):
    def test_vibration_increases_risk(self): self.assertGreater(estimate(.9,2),estimate(.05,2))
    def test_proximity_and_bounds(self):
        self.assertGreater(estimate(.8,1),estimate(.8,9));self.assertLessEqual(estimate(1,0,10,True),1)

class SensorTests(unittest.TestCase):
    def test_spoof_and_trust_drop(self):
        w=World.create();w.emit_vibration(w.position,1);s=SensorSuite();s.set_spoof(True); readings,alert=s.read(w)
        self.assertEqual(readings[-1].vibration,.015);self.assertTrue(alert);self.assertLess(s.trust['S-04'],.96)
    def test_yield_discrepancy_review(self): self.assertTrue(reconcile_yield(10,30)['alert'])

class LedgerTests(unittest.TestCase):
    def test_chain_and_tamper_detection(self):
        l=Ledger();l.append('a',{'x':1});l.append('b',{'x':2});self.assertTrue(l.verify()[0]);l.events[0]['payload']['x']=9;self.assertFalse(l.verify()[0])

class SimulationTests(unittest.TestCase):
    def test_tick_and_water_cut(self):
        m=Mission();m.tick();old=m.world.water;m.cut_water(20);self.assertLess(m.world.water,old);self.assertTrue(m.verification()[0])
    def test_reset(self):
        m=Mission();m.tick();fresh=m.reset();self.assertEqual(fresh.world.extracted,0);self.assertEqual(fresh.world.water,m.config.initial_water)

if __name__=='__main__': unittest.main()
