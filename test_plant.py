import unittest
from plant import Plant, MockPID

class TestPlant(unittest.TestCase):
    def test_idle_closed(self):
        p=Plant(); p.step(0,0,.1); self.assertAlmostEqual(p.level,60)
    def test_pump_and_drain(self):
        p=Plant(); initial=p.height
        for _ in range(500): p.step(100,0,.1)
        self.assertGreater(p.height,initial)
        before=p.height
        for _ in range(500): p.step(0,100,.1)
        self.assertLess(p.height,before)
    def test_mass_balance(self):
        p=Plant(); before=p.height*p.area; dt=.1
        p.step(100,80,dt)
        self.assertAlmostEqual(p.height*p.area,before+(p.inlet-p.outlet-p.spill)*dt)
    def test_bounds_and_overflow(self):
        p=Plant(height=2,rpm=1450); p.step(100,0,.1)
        self.assertAlmostEqual(p.height,2); self.assertGreater(p.spill,0)
        p=Plant(height=0); p.step(0,100,.1); self.assertEqual(p.height,0)
    def test_pid(self):
        pid=MockPID(); self.assertEqual(pid.step(95,0,True,.1),100)
        self.assertEqual(pid.step(95,0,False,.1),0)

if __name__=='__main__': unittest.main()
