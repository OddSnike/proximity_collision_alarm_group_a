try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from proximity_collision_alarm_error import ProximityCollisionAlarmError


class ProximityCollisionAlarm:
    def __init__(self):
        pass

    def get_distance(self) -> float:
        pass

    def set_buzzer(self, state: bool) -> None:
        pass

    def update_alarm(self) -> None:
        pass

    def stop_alarm(self) -> None:
        pass

    def cleanup(self) -> None:
        pass
