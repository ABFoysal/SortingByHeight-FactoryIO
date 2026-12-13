FUNCTION_BLOCK HeightSorter
VAR_INPUT
    StartCmd : BOOL;
    StopCmd : BOOL;
    ResetCmd : BOOL;
    AtStation : BOOL;
    TallBeam : BOOL;
    LeftExit : BOOL;
    RightExit : BOOL;
END_VAR
VAR_OUTPUT
    Feed : BOOL;
    LeftDrive : BOOL;
    RightDrive : BOOL;
    Alarm : BOOL;
    StepNo : INT;
    LeftCount : DINT;
    RightCount : DINT;
END_VAR
VAR
    StartOld : BOOL;
    NewStart : BOOL;
    Ticks : INT;
END_VAR
NewStart := StartCmd AND NOT StartOld;
StartOld := StartCmd;
IF LeftExit AND RightExit THEN
    StepNo := 90;
ELSIF StepNo = 90 THEN
    IF ResetCmd AND NOT StartCmd AND NOT StopCmd AND (NOT AtStation AND NOT TallBeam AND NOT LeftExit AND NOT RightExit) THEN
        StepNo := 0;
    END_IF;
ELSIF StopCmd OR ResetCmd THEN
    StepNo := 0;
ELSE
    IF StepNo = 0 THEN
        IF NewStart AND NOT AtStation AND NOT LeftExit AND NOT RightExit THEN
            StepNo := 10;
        END_IF;
    ELSIF StepNo = 10 THEN
        IF LeftExit OR RightExit THEN
            StepNo := 90;
        ELSIF AtStation THEN
            Ticks := 0;
            StepNo := 15;
        END_IF;
    ELSIF StepNo = 15 THEN
        Ticks := Ticks + 1;
        IF NOT AtStation OR LeftExit OR RightExit THEN
            StepNo := 90;
        ELSIF Ticks >= 3 THEN
            IF TallBeam THEN
                StepNo := 30;
            ELSE
                StepNo := 20;
            END_IF;
            Ticks := 0;
        END_IF;
    ELSIF (StepNo = 20) OR (StepNo = 30) THEN
        Ticks := Ticks + 1;
        IF ((StepNo = 20) AND RightExit) OR ((StepNo = 30) AND LeftExit) OR (Ticks >= 100) THEN
            StepNo := 90;
        ELSIF LeftExit OR RightExit THEN
            IF StepNo = 20 THEN
                IF LeftCount < 2000000000 THEN
                    LeftCount := LeftCount + 1;
                END_IF;
            ELSE
                IF RightCount < 2000000000 THEN
                    RightCount := RightCount + 1;
                END_IF;
            END_IF;
            Ticks := 0;
            StepNo := 40;
        END_IF;
    ELSIF StepNo = 40 THEN
        Ticks := Ticks + 1;
        IF LeftExit AND RightExit THEN
            StepNo := 90;
        ELSIF NOT AtStation AND NOT LeftExit AND NOT RightExit AND NOT TallBeam THEN
            StepNo := 10;
        ELSIF Ticks >= 100 THEN
            StepNo := 90;
        END_IF;
    ELSE
        StepNo := 90;
    END_IF;
END_IF;
Alarm := StepNo = 90;
Feed := StepNo = 10;
LeftDrive := StepNo = 20;
RightDrive := StepNo = 30;
END_FUNCTION_BLOCK
