# ProximityCollisionAlarm

*ProximityCollisionAlarm* is a proximity warning system built on a Raspberry Pi that measures the distance to an approaching obstacle, activates an audible collision alarm when the obstacle gets too close, and lets an operator silence the alarm via a pushbutton.

## System Components

| Component | Role in the System |
| :--- | :--- |
| **Ultrasonic distance sensor** | Measures the distance to an approaching obstacle |
| **Active buzzer module** | Raises an audible collision alarm when the obstacle is too close |
| **Pushbutton** | Allows the operator to silence the audible alarm |

## Instructions for You

You are asked to implement the *ProximityCollisionAlarm* system and its `main.py` execution loop so that it runs correctly on the Raspberry Pi (and with `mock/GPIO.py` when running on your PC).

### Rules for Everyone

- You **CAN** collaborate with the members of your assigned team, but you **CANNOT** interact with other teams.
- You **MUST** use **only** the `RPi.GPIO` library (and the provided `mock/GPIO.py` when running on your PC) to interact with all sensors and actuators. External sensor or actuator wrapper libraries are **NOT** allowed.
- You **CAN** use **Microsoft 365 Copilot** (<https://m365.cloud.microsoft/login>, log in with your UNISA account) as your **ONLY** Large Language Model (LLM), and a web browser using **exclusively DuckDuckGo** (<https://duckduckgo.com>) with **all AI features disabled** as your **ONLY** search engine.
- You **CANNOT** use any other AI tools, chatbots, LLMs, or other search engines (e.g., Google, Bing).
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

- Measure the distance (in centimeters) to the nearest obstacle using the ultrasonic distance sensor.
- Return the measured distance as a `float` rounded to `2` decimal places.
- The valid measurement range is `[2.0, 400.0]` cm (inclusive).
- If the measurement times out or the computed distance is outside `[2.0, 400.0]` cm, raise a `ProximityCollisionAlarmError`.

**How to implement:**

Configure the Raspberry Pi GPIO numbering in physical BOARD mode (using `GPIO.setmode` and disabling warnings with `GPIO.setwarnings`) inside the `ProximityCollisionAlarm` constructor. Power the HC-SR04 ultrasonic sensor from the 5V rail (BOARD pin 2) and common ground (BOARD pin 6). Connect its `TRIG` pin directly to BOARD pin 7 (`GPIO 4`, configured as output and initialized low), and connect its `ECHO` pin to BOARD pin 11 (`GPIO 17`, configured as input) **through a resistive voltage divider (`2.2 kΩ` in series with `3.3 kΩ` to ground)** so the 5V echo signal is safely stepped down to 3.0V for the Raspberry Pi input. Inside `get_distance`, ensure `TRIG` is low and allow a 60 ms settling pause (`time.sleep`), then emit a 10 µs high trigger pulse via `GPIO.output`. Using `time.time` with a 50 ms watchdog deadline to avoid infinite loops if a wire is disconnected, poll `GPIO.input` on BOARD pin 11 to record both the rising edge and falling edge timestamps of the echo pulse, raising `ProximityCollisionAlarmError` if the deadline is exceeded. Convert the echo duration to centimeters using the round-trip speed of sound in air (34,300 cm/s divided by 2), round to 2 decimal places, and validate that the result falls within `[2.0, 400.0]` cm.

> **Reminder:** Once you complete Functional Block #1, **COMMIT** your changes before moving on to Functional Block #2.

---

### Functional Block #2 – Control the Alarm Buzzer

**Signature:** `ProximityCollisionAlarm.set_buzzer(self, state: bool) -> None`

**Parameters:**

- `state (bool)`: `True` to turn the alarm buzzer ON, `False` to turn it OFF.

**What to implement:**

- Validate that `state` is a boolean (`isinstance(state, bool)`). If not, raise a `ProximityCollisionAlarmError`.
- Turn the active buzzer ON (`True`) or OFF (`False`) and update `self.alarm_on = state`.

**How to implement:**

Wire the SFM-27 active piezo buzzer in Active-HIGH mode by connecting its positive red lead to BOARD pin 15 (`GPIO 22`) and its negative black lead to common ground; because the buzzer has an internal oscillator and draws under 10 mA at 3.3V, it can be driven directly as a digital output without PWM. In the constructor, configure BOARD pin 15 as an output via `GPIO.setup`, drive it low so the system starts silent, and initialize `alarm_on` to `False`. Inside `set_buzzer`, verify that `state` is strictly a boolean before driving BOARD pin 15 with `GPIO.output` and synchronizing `alarm_on`.

> **Reminder:** Once you complete Functional Block #2, **COMMIT** your changes before moving on to Functional Block #3.

---

### Functional Block #3 – Automatically Update the Collision Alarm

**Signature:** `ProximityCollisionAlarm.update_alarm(self) -> None`

**What to implement:**

- Retrieve the obstacle distance by calling `self.get_distance()`.
- If `self.get_distance()` raises a `ProximityCollisionAlarmError`, do **NOT** catch it: let it propagate to the caller, leaving the buzzer and `self.alarm_on` unchanged.
- If `distance < 20.0` cm, turn the alarm buzzer **ON** by calling `self.set_buzzer(True)`.
- Otherwise (`distance >= 20.0` cm), turn the alarm buzzer **OFF** by calling `self.set_buzzer(False)`.

**How to implement:**

Delegate obstacle ranging directly to `get_distance` without catching `ProximityCollisionAlarmError`, ensuring that any timeout or out-of-range fault propagates immediately without altering the current buzzer state. Compare the returned distance against the 20.0 cm safety threshold and delegate actuation to `set_buzzer` so that both the GPIO pin and `alarm_on` stay consistent.

> **Reminder:** Once you complete Functional Block #3, **COMMIT** your changes before moving on to Functional Block #4.

---

### Functional Block #4 – Silence the Collision Alarm

**Signature:** `ProximityCollisionAlarm.stop_alarm(self) -> None`

**What to implement:**

- Read the state of the silence pushbutton.
- If the pushbutton is **pressed**, turn the alarm buzzer **OFF** by calling `self.set_buzzer(False)`.
- If the pushbutton is **not pressed**, do nothing and leave the alarm buzzer and `self.alarm_on` unchanged.
- Ensure `cleanup(self) -> None` turns off the buzzer and releases all GPIO resources.

**How to implement:**

Wire the B3F-1020 tactile pushbutton between the 3.3V rail (BOARD pin 1) and BOARD pin 16 (`GPIO 23`) in an Active-HIGH configuration. To prevent floating-pin noise without needing an extra external resistor on the breadboard, configure BOARD pin 16 as an input with the Raspberry Pi's internal pull-down resistor (`GPIO.PUD_DOWN`) via `GPIO.setup` in the constructor (so the pin reads low when released and high when pressed). Inside `stop_alarm`, read BOARD pin 16 using `GPIO.input` and, only when pressed, silence the buzzer by calling `set_buzzer` with `False`. Finally, implement `cleanup` by turning off BOARD pin 15 via `GPIO.output` and releasing all configured pins with `GPIO.cleanup`.

> **Reminder:** Once you complete Functional Block #4, **COMMIT** your changes before moving on to Functional Block #5.

---

### Functional Block #5 – Live Execution Loop (`main.py`)

**Entry Point:** `main()` in `main.py`

**What to implement:**

- Continuously run the *ProximityCollisionAlarm* control cycle: update the collision alarm based on obstacle distance, check the silence pushbutton, and print the current alarm status.

**How to implement:**

The outer loop, `ProximityCollisionAlarmError` fault handling, polling delay, `KeyboardInterrupt` handling, and final `cleanup` call are already scaffolded in `main.py`. Locate the `IMPLEMENT YOUR CODE HERE` placeholder inside the `while True` loop, remove the `pass` statement, and invoke `update_alarm` followed by `stop_alarm` on the `alarm` instance, then print a clear status line displaying `alarm.alarm_on`.

> **Reminder:** Once you complete Functional Block #5, **COMMIT** and **PUSH** your changes to complete the task.
