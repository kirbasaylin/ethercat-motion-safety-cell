# Next motion-model revision

Proposed simulation parameters and acceptance targets. These are not hardware ratings
or measured drive results. The current model and its saved results have not changed.

## Axis envelope

| Parameter | X | Y |
|---|---:|---:|
| Travel | 600 mm | 350 mm |
| Maximum velocity | 1,200 mm/s | 750 mm/s |
| Maximum acceleration | 4,000 mm/s² | 3,000 mm/s² |
| Encoder resolution | 20-bit equivalent | 20-bit equivalent |
| Following-error warning | 0.35 mm | 0.30 mm |
| Following-error trip | 0.75 mm | 0.65 mm |
| Homing velocity | 80 mm/s | 60 mm/s |
| Nominal task cycle | 1 ms | 1 ms |

Define encoder scaling before implementing quantization: 20-bit resolution per motor
revolution requires mechanical travel per revolution. It is not automatically 20 bits
over the full axis stroke. Also define travel origin, homing direction and switch locations.

## Coordinated-move targets

| Quantity | X | Y |
|---|---:|---:|
| Start position | 50 mm | 40 mm |
| End position | 500 mm | 290 mm |
| Proposed peak velocity | 820 mm/s | 460 mm/s |
| Proposed peak following error | 0.118 mm | 0.096 mm |
| Proposed final position error | 0.012 mm | 0.009 mm |

Proposed duration: 1.284 s. The travel and duration imply average velocities of about
350.47 mm/s and 194.70 mm/s. The existing cubic profile would peak at about 525.70 mm/s
and 292.06 mm/s for this move, not 820 and 460 mm/s. A different velocity profile and
its acceleration constraints must therefore be defined if the proposed peaks are required.
For an exactly coordinated straight-line move, velocity ratios follow the displacement
ratio of 450:250; the proposed rounded peak values are only approximate.

Following and endpoint errors must be calculated from a specified plant model and trace.
Do not insert the target values into a results table as if they had been observed.

## Fault campaign

| Stimulus | Required modeled response |
|---|---|
| EtherCAT slave loss | Motion disabled within three modeled cycles |
| Encoder freeze | Following-error trip |
| Encoder offset | Position-plausibility fault |
| E-stop input | Motion disable and safe-state transition |
| Drive power loss | Axis faulted |
| Following-error increase | Warning and then trip as thresholds are crossed |
| Homing switch stuck | Homing timeout |
| Unexpected limit | Inhibit motion in the affected direction |
| Network recovery | No automatic restart |
| Power restoration | Explicit reset and re-home |

The current Boolean fault inputs do not implement these mechanisms individually.
Encoder faults need separate physical-position and reported-position channels. Network
loss needs a defined detection window. Controlled stopping requires deceleration and
load behavior; an immediate position hold is not a physical stop model or safety validation.

## Regression plan

| Group | Planned cases |
|---|---:|
| Nominal trajectories | 20 |
| Homing and state machine | 14 |
| Following error | 12 |
| Network faults | 10 |
| Encoder faults | 10 |
| E-stop and safety-state inputs | 8 |
| Power interruption | 6 |
| Restart interlocks | 6 |
| Total | 86 |

There are currently seven test methods with parameterized fault subcases. The table is
a coverage plan, not an executed test summary. Each new case needs a distinct stimulus
and assertion before it contributes to the count.

## Trace requirements

Export command position, physical position, encoder-reported position, following error,
warning, trip, axis enable and cell state for every scan. Record injection time and fault
detection time separately. The supplied freeze example has no command-position values
after injection, so its stated 0.91 mm error cannot yet be independently recomputed.
Generate the example from the model and verify error = command minus reported position.
