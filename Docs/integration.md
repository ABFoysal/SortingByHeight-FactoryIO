# Virtual commissioning guide

## Execution contract

Use one non-retentive instance of `HeightSorter`, cold initialized to zero. Call once per **50 ms** cyclic task. Collect all inputs before the call and apply outputs together afterwards. Changing the period changes every timeout. A 100 ms task doubles the dwell times.

| Signal | Direction | Meaning |
|---|---|---|
| StartCmd | In, BOOL | Rising edge after release |
| StopCmd | In, BOOL | Active-high stop, including a simultaneous start |
| ResetCmd | In, BOOL | Pulse while stopped with StartCmd and StopCmd released |
| StepNo | Out, INT | Current sequence state |
| Alarm | Out, BOOL | Latched state 90 |

## Station layout

Use the [Factory I/O Sorting by Height (Basic) scene](https://docs.factoryio.com/manual/scenes/sorting-by-height-basic/) as a starting point for a custom layout. The logical interface assumes a centered carton, two aligned height sensors and a confirmation sensor at each discharge. Adjust sensor placement or add sensors as needed. Keep just one carton in the transfer zone.

| Logical signal | Direction | Meaning when true |
|---|---|---|
| AtStation | In | Lower beam blocked by either carton size at the decision point |
| TallBeam | In | Upper beam blocked by a tall carton |
| LeftExit / RightExit | In | Carton reached the respective discharge |
| Feed | Out | Advance the input conveyor and forward transfer towards the station |
| LeftDrive / RightDrive | Out | Route across the chain transfer in the requested direction |
| LeftCount / RightCount | Out | Cumulative DINT totals, capped at two billion |

Use separate continuously running takeaway belts in the simulation so the carton clears the exit after transfer stops. Confirm the left/right convention from the infeed perspective. Normalize beam polarity using the tag monitor. A single upper sensor cannot detect its own failure. An upper beam stuck low would misclassify tall cartons.

## Acceptance exercise

1. In a virtual scene check one short box and one tall box in isolation. Compare the commanded route with each exit signal.
2. Hold the correct exit high. Confirm just one increment and a state 40 timeout after 5 s.
3. Present the wrong exit during transfer. Expect state 90 with no count. Clear both beams and both exits before reset.
4. Stop during transfer. Remove the virtual carton before starting a new cycle.

The offline plant generates exit feedback from the requested direction, so it cannot detect a physically reversed diverter. The separate unit tests deliberately inject incorrect feedback.

## Porting notes

The ST block has a declaration section and an implementation after the last END_VAR. For a split editor place these in the respective panes. The SCL draft uses block-local identifiers and requires an external-source import, vendor compilation and an instance DB. No absolute I/O addresses are assigned. Map logical tags to the selected simulator driver and verify polarity and units independently.

[Offline checks](../Tests/test_controller.py) compare declarations and bodies after stripping the Siemens identifier prefixes. Update both files together. The [runner](../Simulation/scan.py) supports only this block’s simple assignments, comparisons, logical operators, addition and IF branches. It assumes valid types, zero-initialized memory and scan-perfect sampling. It has no PLC communications or safety rating.
