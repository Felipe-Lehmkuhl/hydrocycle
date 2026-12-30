import unittest
from hydrocycle import Window,Cycle,Plan,parse_time,load_plan
class ScheduleTests(unittest.TestCase):
    def test_window(self):
        w=Window(360,720); self.assertFalse(w.active(359));self.assertTrue(w.active(360));self.assertTrue(w.active(1079));self.assertFalse(w.active(1080))
    def test_wrap(self):
        w=Window(1380,120);self.assertTrue(w.active(0));self.assertFalse(w.active(60));self.assertTrue(w.active(1439))
    def test_full_day(self): self.assertTrue(all(Window(800,1440).active(t) for t in range(1440)))
    def test_cycle_wrap(self):
        c=Cycle(Window(1430,30),8,12);self.assertTrue(c.active(1430));self.assertFalse(c.active(1439));self.assertTrue(c.active(2));self.assertFalse(c.active(20))
    def test_truncation(self): self.assertEqual(sum(Cycle(Window(0,26),10,20).active(t) for t in range(1440)),16)
    def test_plan(self):
        p=Plan(Window(0,600),Cycle(Window(0,600),10,60),Cycle(Window(0,1440),15,60))
        self.assertEqual(p.daily_minutes(),{"light":600,"fan":100,"pump":360})
        self.assertEqual(p.daily_minutes(False)["pump"],0)
        self.assertTrue(p.at(0,False).light);self.assertFalse(p.at(0,False).pump)
        self.assertAlmostEqual(p.daily_energy_kwh({"light":60,"fan":12,"pump":20})["total"],.74)
    def test_transitions(self):
        p=Plan(Window(60,60),Cycle(Window(0,1440),1440,1440),Cycle(Window(120,10),10,10))
        transitions=list(p.transitions())
        self.assertEqual([t for t,_ in transitions],[0,60,120,130])
    def test_parse(self):
        self.assertEqual(parse_time("23:59"),1439)
        for v in ("24:00","00:60","5","abc"):
            with self.assertRaises(ValueError): parse_time(v)
    def test_validation(self):
        for f in (lambda:Window(1440,1),lambda:Window(0,0),lambda:Cycle(Window(0,1),2,1),lambda:Window(True,1)):
            with self.assertRaises(ValueError): f()
    def test_load(self):
        p=load_plan({"light":{"start":"06:00","duration_min":720},"fan":{"start":"06:00","duration_min":720,"on_min":20,"period_min":60},"pump":{"start":"00:00","duration_min":1440,"on_min":10,"period_min":60}})
        self.assertEqual(p.daily_minutes(),{"light":720,"fan":240,"pump":240})
if __name__=="__main__": unittest.main()
