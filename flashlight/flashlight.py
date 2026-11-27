import RPi.GPIO as GPIO
import time
import sys

BUTTON_0_PIN = 16
LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(LED_0_PIN, GPIO.OUT)

prev_input_level = GPIO.input(BUTTON_0_PIN)
led_state = GPIO.LOW

try:
    while True:
        current_input_level = GPIO.input(BUTTON_0_PIN)
        if (current_input_level == GPIO.HIGH and prev_input_level == GPIO.LOW):
            led_state = not led_state
            GPIO.output(LED_0_PIN, led_state)
        prev_input_level = current_input_level
        time.sleep(0.01)
except KeyboardInterrupt:
    print("Got Keyboard Interrupt. Cleaning up and exiting")
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit()