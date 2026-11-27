import RPi.GPIO as GPIO
import time
import sys

BUTTON_0_PIN = 16
LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(LED_0_PIN, GPIO.OUT)

def rising_edge_callback(BUTTON_0_PIN):
    print("In rising_edge_callback")
    while (GPIO.input(BUTTON_0_PIN) == GPIO.HIGH):
        GPIO.output(LED_0_PIN, GPIO.HIGH)
        print("abc")
        time.sleep(0.1)
    print("Leaving rising_edge_callback")
    GPIO.output(LED_0_PIN, GPIO.LOW)

GPIO.add_event_detect(BUTTON_0_PIN, GPIO.RISING, callback=rising_edge_callback, bouncetime=10)

cnt = 0
try:
    while True:
        time.sleep(1)
        print(cnt)
        cnt = cnt + 1
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit()