import RPi.GPIO as GPIO
import time
import sys

BUTTON_0_PIN = 16
LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN)
GPIO.setup(LED_0_PIN, GPIO.OUT)

prev_input_level = GPIO.input(BUTTON_0_PIN)
led_state = GPIO.LOW

try:
    while True:
        edge_detect = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO_RISING, timeout=1000)
        if edge_detect is None:
            print('Timeout occurred')
        else:
            print('Edge detected on channel', edge_detect)
            led_state = not led_state
            GPIO.output(LED_0_PIN, led_state)
        time.sleep(0.01)
except KeyboardInterrupt:
    print("Got Keyboard Interrupt. Cleaning up and exiting")
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit()