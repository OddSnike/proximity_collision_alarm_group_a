import time

try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from proximity_collision_alarm_error import ProximityCollisionAlarmError


class ProximityCollisionAlarm:
    TRIGGER_PIN = 7
    ECHO_PIN = 11
    BUZZER_PIN = 15
    BUTTON_PIN = 16
    alarm_on = None

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.TRIGGER_PIN, GPIO.OUT)
        GPIO.output(self.TRIGGER_PIN, GPIO.LOW)
        GPIO.setup(self.ECHO_PIN, GPIO.IN)
        GPIO.setup(self.BUZZER_PIN, GPIO.OUT)
        self.alarm_on = False
        GPIO.setup(self.BUTTON_PIN,GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def get_distance(self) -> float:
        GPIO.output(self.TRIGGER_PIN, GPIO.LOW)
        time.sleep(60 / 1_000)
        GPIO.output(self.TRIGGER_PIN, GPIO.HIGH)
        time.sleep(10 /1_000_000)
        GPIO.output(self.TRIGGER_PIN, GPIO.LOW)

        deadline = time.time() + 0.05

        while GPIO.input(11) == GPIO.LOW:
            if time.time() > deadline:
                raise ProximityCollisionAlarmError

        start_time = time.time()

        # Wait for falling edge (50 ms watchdog)
        deadline = time.time() + 0.05

        while GPIO.input(11) == GPIO.HIGH:
            if time.time() > deadline:
                raise ProximityCollisionAlarmError

        end_time = time.time()

        # Calculate distance in centimeters
        pulse_duration = end_time - start_time
        distance = round(pulse_duration * 34300 / 2, 2)

        # Validate distance
        if not 2.0 <= distance <= 400.0:
            raise ProximityCollisionAlarmError

        return distance


    def set_buzzer(self, state: bool) -> None:
        if type(state) is not bool:
            raise ProximityCollisionAlarmError

        GPIO.output(self.BUZZER_PIN, state)
        self.alarm_on = state

    def update_alarm(self) -> None:
        distance = self.get_distance()

        if distance < 20:
            self.set_buzzer(True)
        else:
            self.set_buzzer(False)

    def stop_alarm(self) -> None:
        state = GPIO.input(self.BUTTON_PIN)

        if state:
            self.set_buzzer(False)

    def cleanup(self) -> None:
        GPIO.cleanup(self.TRIGGER_PIN)
        GPIO.cleanup(self.ECHO_PIN)
        GPIO.output(self.BUZZER_PIN, GPIO.LOW)
        GPIO.cleanup(self.BUZZER_PIN)
        GPIO.cleanup(self.BUTTON_PIN)
