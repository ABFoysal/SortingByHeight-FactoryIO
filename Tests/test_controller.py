import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Simulation"))
from scan import PLC, SOURCE, BODY, TEXT
from demo import run


class Checks(unittest.TestCase):
    def test_same_scl_logic(self):
        scl = SOURCE.with_suffix(".scl").read_text(encoding="utf8")
        decl, body = scl.split("BEGIN")
        self.assertEqual(decl.replace('"', ''), TEXT.rsplit("END_VAR", 1)[0] + "END_VAR\n")
        self.assertEqual(body.split("END_FUNCTION_BLOCK")[0].strip().replace("#", ""), BODY)

    def route(self, tall):
        p = PLC()
        p.scan(StartCmd=True)
        for _ in range(4):
            d = p.scan(AtStation=True, TallBeam=tall)
        self.assertEqual(d["StepNo"], 30 if tall else 20)
        return p

    def test_mix(self):
        rows = run()
        self.assertEqual((rows[-1]["LeftCount"], rows[-1]["RightCount"]), (3, 3))
        for r in rows:
            self.assertLessEqual(sum(r[k] for k in ("Feed", "LeftDrive", "RightDrive")), 1)
            self.assertFalse(r["Alarm"])

    def test_route_latched_and_exit_counted_once(self):
        for tall in (True, False):
            p = self.route(tall)
            self.assertTrue(p.scan(TallBeam=not tall)["RightDrive" if tall else "LeftDrive"])
            for _ in range(5):
                d = p.scan(LeftExit=not tall, RightExit=tall)
            self.assertEqual(d["RightCount" if tall else "LeftCount"], 1)
            self.assertFalse(d["Feed"])

    def test_wrong_exit_and_reset(self):
        p = self.route(False)
        self.assertTrue(p.scan(RightExit=True)["Alarm"])
        self.assertTrue(p.scan(ResetCmd=True, AtStation=True)["Alarm"])
        self.assertEqual(p.scan(ResetCmd=True)["StepNo"], 0)

    def test_lost_box(self):
        p = PLC()
        p.scan(StartCmd=True)
        p.scan(AtStation=True)
        self.assertTrue(p.scan()["Alarm"])

    def test_transfer_timeout(self):
        p = self.route(True)
        for _ in range(99):
            self.assertTrue(p.scan()["RightDrive"])
        self.assertTrue(p.scan()["Alarm"])

    def test_blocked_exit(self):
        p = self.route(True)
        for _ in range(101):
            d = p.scan(RightExit=True)
        self.assertTrue(d["Alarm"])
        self.assertEqual(d["RightCount"], 1)

    def test_stop_and_restart(self):
        p = self.route(True)
        self.assertEqual(p.scan(StopCmd=True, StartCmd=True)["StepNo"], 0)
        self.assertFalse(p.scan(StartCmd=True)["Feed"])
        p.scan()
        self.assertTrue(p.scan(StartCmd=True)["Feed"])

    def test_conflict(self):
        self.assertTrue(PLC().scan(LeftExit=True, RightExit=True)["Alarm"])
