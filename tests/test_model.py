import unittest
from model import MotionCell,Inputs,State,scenario

class MotionTests(unittest.TestCase):
    def ready(self):
        c=MotionCell(); c.step(Inputs(enable=True,home=True))
        for _ in range(1100): c.step(Inputs(enable=True))
        self.assertTrue(c.homed); return c
    def test_move_requires_home(self):
        c=MotionCell(); c.step(Inputs(enable=True,move=True))
        self.assertEqual(c.state,State.DISABLED); self.assertEqual(c.actual,[0,0])
    def test_two_axis_endpoint_and_path(self):
        c=self.ready(); c.step(Inputs(enable=True,move=True))
        for _ in range(1500):
            c.step(Inputs(enable=True))
            self.assertAlmostEqual(c.actual[0],2*c.actual[1],places=8)
        self.assertEqual(c.state,State.READY)
        self.assertLess(abs(c.actual[0]-100),.05)
    def test_all_injected_faults_disable_same_scan(self):
        for fault in ('network_ok','encoder_ok','safety_ok','power_ok'):
            with self.subTest(fault=fault):
                rows=scenario(fault)
                self.assertEqual(rows[1600]['state'],'FAULT'); self.assertFalse(rows[1600]['enabled'])
                self.assertFalse(rows[1600]['homed']); self.assertEqual(rows[1699]['state'],'FAULT')
                self.assertEqual(rows[1720]['state'],'DISABLED')
                self.assertEqual(rows[1751]['state'],'HOMING')
                self.assertEqual(rows[-1]['state'],'READY')
                self.assertLess(abs(rows[-1]['x_actual_mm']-100),.05)
    def test_reset_does_not_restart(self):
        c=self.ready(); c.step(Inputs(safety_ok=False))
        c.step(Inputs(reset=True,enable=True)); self.assertEqual(c.state,State.FAULT)
        c.step(Inputs()); c.step(Inputs(reset=True)); self.assertEqual(c.state,State.DISABLED)
        self.assertFalse(c.enabled or c.homed)
    def test_following_error_trip(self):
        c=self.ready(); c.following_limit=.01; c.step(Inputs(enable=True,move=True))
        for _ in range(100): c.step(Inputs(enable=True))
        self.assertEqual(c.alarm,'FOLLOWING_ERROR'); self.assertFalse(c.enabled)
    def test_deterministic_trace(self):
        self.assertEqual(scenario('network_ok'),scenario('network_ok'))
    def test_parameter_validation(self):
        with self.assertRaises(ValueError): MotionCell(tau=0)
        with self.assertRaises(ValueError): MotionCell().step(Inputs(),float('nan'))

if __name__=='__main__': unittest.main()
