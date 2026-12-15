"""
Live execution script for ProximityCollisionAlarm on Raspberry Pi.
"""
import time
from proximity_collision_alarm import ProximityCollisionAlarm
from proximity_collision_alarm_error import ProximityCollisionAlarmError


def main():
    print("=== ProximityCollisionAlarm (Real Hardware Mode) ===")
    print("Press Ctrl+C to stop.\n")

    alarm = ProximityCollisionAlarm()

    try:
        while True:
            try:
                time.sleep(2)
                alarm.set_buzzer(True)
                time.sleep(2)
                alarm.set_buzzer(False)
            except ProximityCollisionAlarmError as e:
                print(f"[FAULT] {e}")
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nShutting down ProximityCollisionAlarm...")
    finally:
        alarm.cleanup()


if __name__ == "__main__":
    main()
