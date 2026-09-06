# Design basis · MOT-001 · Rev A

Two axes follow a common normalized cubic profile s(u)=3u²−2u³ over a 1 s move;
X travels 100 mm and Y 50 mm. Both axes use the same 20 ms first-order response constant.
This deliberately produces a 2:1 path relationship in the model. It is not an NC kernel,
PLCopen implementation or a demonstration of real synchronized drive motion.
The trajectory has zero endpoint velocity; acceleration is not continuous at endpoints.

The nominal scan stimulus is 1 ms with seeded uniform ±10 µs perturbations (seed 4680).
An exact exponential update a += (c-a)*(1-exp(-dt/tau)) avoids numerical dependence on
Euler integration. Following error above 8 mm latches a fault. Settling requires endpoint
error below 0.05 mm. No torque, backlash, current limit, hard stop or braking model is present.

## State and restart policy
DISABLED → HOMING on enable plus a fresh home edge. HOMING → READY at simulated zero
and settled error. READY → MOVE on fresh move edge. MOVE → READY after settling.
Dropping enable invalidates home. Any network, encoder, emergency-stop or power fault
latches FAULT and invalidates home. Reset requires healthy inputs and enable/home/move
released; reset returns to DISABLED. Re-enable and home are separate subsequent actions.
The model holds position on a fault. This is an abstraction, not a claim that removing
torque causes instantaneous stopping or that a vertical load remains supported.

## Network and safety boundary
Proposed chain: TwinCAT master → EtherCAT coupler → digital I/O → axis X → axis Y.
TwinSAFE safety I/O/logic and drive safety functions would provide the separate safety
path. FSoE is not implemented. Boolean health inputs are injected by the regression.
EtherCAT distributed clocks are also not simulated: the timing CSV contains generated
task-period stimulus only. Do not present its statistics as measured jitter or DC sync.

## Native integration work
FB_MotionSupervisor.st is an uncompiled POU draft. Create a TwinCAT solution, configure
two NC axes, link actual PDOs and implement an adapter using the selected PLCopen motion
library. Supervise Busy/Done/Error, command abortion and timeouts for each axis; combine
Done only after both axes acknowledge the same command. Select a supported coordinated
motion method and license. The draft does not itself coordinate axes or enforce timeout.
Compile and test in the selected runtime before mapping any hardware. TwinSAFE logic
must be engineered and validated separately; ordinary Structured Text is not FSoE logic.

## Measurement plan
Record actual task cycle time, task execution time, missed cycles, working-counter state,
DC deviation, position command, actual position and following error. Export raw traces
with runtime/build, topology, cable lengths, task priority, drive settings and load.
Report timing distribution separately from DC synchronization error. A scope record
needs sample rate, bandwidth, probe type, scaling and a clear trigger definition.
