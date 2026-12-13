"""Generate deterministic synthetic scan records. Run from any directory."""
import csv
from math import pi, sqrt
from scan import PLC, ROOT

DT = 0.05

def run():
    plc = PLC()
    sequence = [False, True, True, False, True, False]
    rows = []
    age = 0
    index = 0
    for k in range(600):
        old = plc.data["StepNo"]
        station = (old == 10 and age >= 12) or old == 15
        exit_seen = old in (20, 30) and age >= 10
        state = plc.scan(StartCmd=k == 0, AtStation=station,
                         TallBeam=station and sequence[index],
                         LeftExit=exit_seen and old == 20,
                         RightExit=exit_seen and old == 30)
        rows.append({"Time_s": round(k * DT, 2), **state})
        age = age + 1 if old == state["StepNo"] else 0
        if old == 40 and state["StepNo"] == 10:
            index += 1
            if index == len(sequence):
                return rows
    raise RuntimeError("Sequence incomplete")


if __name__ == "__main__":
    data = run()
    target = ROOT / "Results" / "scans.csv"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", encoding="utf8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    print(len(data), "scans", data[-1])
