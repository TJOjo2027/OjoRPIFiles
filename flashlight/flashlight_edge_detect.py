import RPi.GPIO as GPIO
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
        edge_detect = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
        if edge_detect is not None:
            led_state = not led_state
            GPIO.output(LED_0_PIN, led_state)
except KeyboardInterrupt:
    print("Got Keyboard Interrupt. Cleaning up and exiting")
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit()