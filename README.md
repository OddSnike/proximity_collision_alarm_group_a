# ProximityCollisionAlarm

*ProximityCollisionAlarm* is a proximity warning system built on a Raspberry Pi that measures the distance to an approaching obstacle, activates an audible collision alarm when the obstacle gets too close, and lets an operator silence the alarm via a pushbutton.

The system includes the following sensors and actuators:

- An **ultrasonic distance sensor** (HC-SR04), used to measure the distance to an approaching obstacle.
- An **active buzzer module** (SFM-27), used to raise an audible collision alarm when the obstacle is too close.
- A **pushbutton** (B3F-1020), used by the operator to silence the audible alarm.

All components are connected to the Raspberry Pi through GPIO pins configured in **BOARD mode** (`GPIO.setmode(GPIO.BOARD)`).

## Hardware Architecture & Wiring (`GPIO.BOARD`)

| Component | Signal / Pin | RPi Physical Pin (`GPIO.BOARD`) | BCM Equivalent | Direction / Mode | Wiring & Electrical Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Ultrasonic (HC-SR04)** | `TRIG` | **Pin 7** | GPIO 4 | `GPIO.OUT` | 60 ms LOW settling + 10 µs HIGH trigger pulse (`3.3V` output) |
| **Ultrasonic (HC-SR04)** | `ECHO` | **Pin 11** | GPIO 17 | `GPIO.IN` | **Must use voltage divider (`2.2 kΩ` / `3.3 kΩ`)** from `5V` Echo to `3.0V` GPIO |
| **Alarm Buzzer (SFM-27)** | `VCC (+)` | **Pin 15** | GPIO 22 | `GPIO.OUT` | Active-HIGH (`True` = ON, `False` = OFF); `-` to GND |
| **Silence Pushbutton** | `SIG` | **Pin 16** | GPIO 23 | `GPIO.IN` | Active-HIGH (`True` = Pressed, `False` = Not pressed; use `10 kΩ` pull-down) |

## Instructions for You

You are asked to implement the *ProximityCollisionAlarm* system and its `main.py` execution loop so that it runs correctly on the Raspberry Pi (and with `mock/GPIO.py` when running on your PC).

### Rules for Everyone

- You **CAN** collaborate with the members of your assigned team, but you **CANNOT** interact with other teams.
- You **CAN** use Large Language Models (LLMs) and online documentation/resources to support your design, wiring, and implementation.
- You **CANNOT** change the signatures of the provided methods, move the provided methods to other classes, or change the names of the provided classes.
- The *ProximityCollisionAlarm* requirements are divided into **5 FUNCTIONAL BLOCKS**, which serve as a to-do list. Address them **one at a time, following the order in which they are provided.**
- Each time you complete a **Functional Block**, **COMMIT** your changes.
- Whenever a Functional Block requires you to handle an error situation, raise a `ProximityCollisionAlarmError` exception. Do **NOT** add error checks that are not required.

## Project Structure

```
proximity_collision_alarm/
├── mock/
│   ├── __init__.py                       # Marks mock as a Python package
│   └── GPIO.py                           # Mock of the RPi.GPIO library (for PC development)
├── proximity_collision_alarm_error.py    # ProximityCollisionAlarmError exception
├── proximity_collision_alarm.py          # ProximityCollisionAlarm class (to be implemented)
├── main.py                               # Live execution loop on Raspberry Pi (to be implemented)
└── README.md
```

## Functional Blocks

### Functional Block #1 – Measure Obstacle Distance

**Signature:** `ProximityCollisionAlarm.get_distance(self) -> float`

**What to implement:**

- Measure and return the obstacle distance in centimeters (`float`, rounded to `2` decimal places) in the inclusive range `[2.0, 400.0]` cm.
- Raise a `ProximityCollisionAlarmError` if the ultrasonic echo times out or if the computed distance is `< 2.0` cm or `> 400.0` cm.

**How to implement:**

1. Define class constants `TRIG_PIN = 7`, `ECHO_PIN = 11`, and `TIMEOUT = 0.05` (`50` ms).
2. In `ProximityCollisionAlarm.__init__(self)`:
   - Call `GPIO.setmode(GPIO.BOARD)` and `GPIO.setwarnings(False)`.
   - Configure `TRIG_PIN` as `GPIO.OUT` and initialize it to `GPIO.LOW`.
   - Configure `ECHO_PIN` as `GPIO.IN`.
3. In `get_distance(self)`:
   - Set `TRIG_PIN` to `GPIO.LOW` and wait `60` ms (`time.sleep(0.06)`) to let the sensor settle.
   - Drive `TRIG_PIN` to `GPIO.HIGH`, wait `10` µs (`time.sleep(0.00001)`), and drive `TRIG_PIN` back to `GPIO.LOW`.
   - Compute `deadline = time.time() + self.TIMEOUT`.
   - Wait while `GPIO.input(self.ECHO_PIN) == GPIO.LOW`, updating `pulse_start = time.time()` in the loop; if `pulse_start > deadline`, raise a `ProximityCollisionAlarmError`.
   - Wait while `GPIO.input(self.ECHO_PIN) == GPIO.HIGH`, updating `pulse_end = time.time()` in the loop; if `pulse_end > deadline`, raise a `ProximityCollisionAlarmError`.
   - Compute `dist = round(((pulse_end - pulse_start) * 34300.0) / 2.0, 2)`.
   - If `dist < 2.0` or `dist > 400.0`, raise a `ProximityCollisionAlarmError`; otherwise return `dist`.

> **Reminder:** Once you complete Functional Block #1, **COMMIT** your changes before moving on to Functional Block #2.

---

### Functional Block #2 – Control the Alarm Buzzer

**Signature:** `ProximityCollisionAlarm.set_buzzer(self, state: bool) -> None`

**What to implement:**

- Validate that `state` is a `bool`; otherwise raise a `ProximityCollisionAlarmError`.
- Turn the active buzzer ON (`True`) or OFF (`False`) and update `self.alarm_on = state`.

**How to implement:**

1. Define class constant `BUZZER_PIN = 15`.
2. In `__init__(self)`: configure `BUZZER_PIN` as `GPIO.OUT`, initialize `GPIO.output(self.BUZZER_PIN, False)`, and set `self.alarm_on = False`.
3. In `set_buzzer(self, state: bool)`:
   - Check `if not isinstance(state, bool): raise ProximityCollisionAlarmError(...)`.
   - Call `GPIO.output(self.BUZZER_PIN, state)` and set `self.alarm_on = state`.

> **Reminder:** Once you complete Functional Block #2, **COMMIT** your changes before moving on to Functional Block #3.

---

### Functional Block #3 – Automatically Update the Collision Alarm

**Signature:** `ProximityCollisionAlarm.update_alarm(self) -> None`

**What to implement:**

- Call `self.get_distance()`. If it raises a `ProximityCollisionAlarmError`, let it propagate without modifying the buzzer or `self.alarm_on`.
- Turn the alarm buzzer ON if `distance < 20.0` cm, otherwise turn it OFF.

**How to implement:**

1. In `update_alarm(self)`:
   - Call `distance = self.get_distance()`.
   - Call `self.set_buzzer(distance < 20.0)`.

> **Reminder:** Once you complete Functional Block #3, **COMMIT** your changes before moving on to Functional Block #4.

---

### Functional Block #4 – Silence the Collision Alarm

**Signature:** `ProximityCollisionAlarm.stop_alarm(self) -> None`

**What to implement:**

- Read the silence pushbutton: if pressed, turn the alarm buzzer OFF; otherwise leave the alarm buzzer and `self.alarm_on` unchanged.

**How to implement:**

1. Define class constant `BUTTON_PIN = 16`.
2. In `__init__(self)`: configure `BUTTON_PIN` as `GPIO.IN`.
3. In `stop_alarm(self)`: check `if GPIO.input(self.BUTTON_PIN):`; when `True`, call `self.set_buzzer(False)`.
4. In `cleanup(self) -> None`: call `GPIO.output(self.BUZZER_PIN, False)` followed by `GPIO.cleanup()`.

> **Reminder:** Once you complete Functional Block #4, **COMMIT** your changes before moving on to Functional Block #5.

---

### Functional Block #5 – Live Execution Loop (`main.py`)

**Entry Point:** `main()` in `main.py`

**What to implement:**

- Continuously run the *ProximityCollisionAlarm* control cycle inside the provided `while True` loop in `main.py`: update the collision alarm based on obstacle distance, check the silence pushbutton, and print the current alarm status.

**How to implement:**

1. Inside the `IMPLEMENT YOUR CODE HERE` section of `main.py` (removing `pass`), call `alarm.update_alarm()` followed by `alarm.stop_alarm()`.
2. Print the current alarm status using `alarm.alarm_on` (the outer `try / except ProximityCollisionAlarmError / KeyboardInterrupt / finally: alarm.cleanup()` structure is already provided).

> **Reminder:** Once you complete Functional Block #5, **COMMIT** and **PUSH** your changes to complete the task.
