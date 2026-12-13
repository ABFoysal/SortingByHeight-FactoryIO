# Height sorting with a chain transfer

A two-beam station classifies one carton at a time. The controller stops the infeed, samples height and latches a direction until the corresponding exit confirms passage.

![Conceptual sorting sequence and simulated drive commands](Results/sequence.svg)

**Offline result** · Six synthetic cartons in 8.40 s, three left and three right. Each colored bar is an active output. The trace covers 169 scans, including the initial scan. The box arrival and exit times are scripted, so the run does not predict conveyor throughput.

## How the controller works

| State | Action | Transition |
|---|---|---|
| 0 | Idle | Rising start with station and exits clear |
| 10 | Feed | Lower beam occupied |
| 15 | Settle for three scans (150 ms) | Sample upper beam once |
| 20 / 30 | Transfer short left or tall right | Count the matching exit once |
| 40 | Wait for the station and exits to clear | Resume feed |
| 90 | Latch fault and drop commands | Clear inputs and reset |

The height decision stays fixed when the carton moves past the upper beam. A missing exit times out after 100 × 50 ms = 5 s. Losing the lower beam during settling, unexpected exit activity during feed, conflicting exits and a blocked exit are tested or explicitly handled. The timeout takes priority over a simultaneous late arrival.

**Try an experiment.** In the [plant model](Simulation/demo.py), change the sequence to six tall cartons. Predict both counts, regenerate the trace and inspect the right drive. Restore the original sequence before checking the reference results.

## Run without PLC software

Download [the standalone replay](Results/replay.html) and open it in a browser. Use **Play**, drag the time slider or choose **Step** for one scan. The replay reads a fixed trace. To change the controller, use Python 3.10 or later from the repository root. No packages are required.

```sh
python -m unittest discover -s Tests -v
python Simulation/demo.py
python Simulation/visual.py
```

## Engineering files

[Structured Text](PLC/HeightSorter.st) · [Siemens SCL draft](PLC/HeightSorter.scl) · [I/O and commissioning notes](Docs/integration.md) · [Scan records](Results/scans.csv) · [Tests](Tests/test_controller.py) · [Scan interpreter](Simulation/scan.py)

## Evidence and limitations

This is an AI-assisted educational reconstruction. The original archive contains Siemens and TwinCAT notes and a target description. Those files remain intact. No original logic or custom scene was recovered.

Nine host checks exercise the ST subset or compare the two source forms. The interpreter uses Python arithmetic and cannot verify vendor syntax, data widths, device timing or field wiring. No TIA Portal build, native Factory I/O run or physical commissioning has been performed. Use for offline study only.
