import RPi.GPIO as GPIO
import sys

BUTTON_0_PIN = 22
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN)
cnt = 0
try:
    while True:
        if (GPIO.input(BUTTON_0_PIN) == GPIO.HIGH):
            cnt += 1
            print(cnt)
except KeyboardInterrupt:
    print("Got Keyboard Interrupt. Cleaning up and exiting")
    GPIO.cleanup()
    sys.exit()