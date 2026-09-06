(* TwinCAT Structured Text supervisory draft. Not a complete .tsproj or safety program.
   Create a Function Block POU and split declaration/implementation at the separator.
   Motion adapter supplies combined axis Done/Busy/Error. NOT compiled in TwinCAT. *)
FUNCTION_BLOCK FB_MotionSupervisor
VAR_INPUT
    Enable, Home, Move, Reset : BOOL;
    NetworkHealthy, EncoderHealthy, SafetyPermissive, PowerHealthy : BOOL;
    HomeDone, MoveDone, MotionError : BOOL;
END_VAR
VAR_OUTPUT
    State : INT := 0; (* 0 disabled,10 homing,20 ready,30 move,90 fault *)
    HomeExecute, MoveExecute, Homed : BOOL;
    Alarm : INT;
END_VAR
VAR
    LastHome, LastMove, LastReset : BOOL;
    HomeEdge, MoveEdge, ResetEdge : BOOL;
    Cause : INT;
END_VAR
(* IMPLEMENTATION *)
HomeEdge := Home AND NOT LastHome;
MoveEdge := Move AND NOT LastMove;
ResetEdge := Reset AND NOT LastReset;
LastHome := Home; LastMove := Move; LastReset := Reset;
HomeExecute := FALSE; MoveExecute := FALSE;
Cause := 0;
IF NOT NetworkHealthy THEN Cause := 1;
ELSIF NOT EncoderHealthy THEN Cause := 2;
ELSIF NOT SafetyPermissive THEN Cause := 3;
ELSIF NOT PowerHealthy THEN Cause := 4;
ELSIF MotionError THEN Cause := 5;
END_IF;
IF Cause <> 0 THEN
    IF State <> 90 THEN Alarm := Cause; END_IF;
    State := 90; Homed := FALSE;
END_IF;
IF State = 90 THEN
    IF (Cause = 0) AND ResetEdge AND NOT (Enable OR Home OR Move) THEN
        State := 0; Alarm := 0;
    END_IF;
    RETURN;
END_IF;
IF NOT Enable THEN State := 0; Homed := FALSE; RETURN; END_IF;
CASE State OF
    0: IF HomeEdge THEN State := 10; END_IF;
    10:
        HomeExecute := TRUE;
        IF HomeDone THEN HomeExecute := FALSE; Homed := TRUE; State := 20; END_IF;
    20: IF MoveEdge AND Homed THEN State := 30; END_IF;
    30:
        MoveExecute := TRUE;
        IF MoveDone THEN MoveExecute := FALSE; State := 20; END_IF;
    ELSE State := 90; Alarm := 6; Homed := FALSE;
END_CASE;
