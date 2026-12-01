import time
import sys
from turtle import heading
import paho.mqtt.client as mqtt
import json
import spidev
sys.path.insert(0, '../utilities')
import adc_utils as adc
adc.initialize_adc()
import RPi.GPIO as GPIO
GPIO.cleanup()

# this callback runs once when the client connects with the broker
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)

# this callback runs whenever a message is received
def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    # TO DO -> CHANGE THIS BELOW BASED ON DATA TRANSFERED
    # TO DO -> MAKE THE STUFF INSIDE DATA BASED ON THE STUFF FROM THE OTHER PUBLISHER'S PAYLOAD
    x = data["x"]
    y = data["y"]
    heading = data["heading"]
    light_status = data["light_status"]
    if light_status is True:
        GPIO.output(LED_0_PIN, GPIO.HIGH)
    else:
        GPIO.output(LED_0_PIN, GPIO.LOW)

# Read command line arguments and set the publish and subscribe topic names
# based on the command line arguments
numArgs = len(sys.argv)
my_name = sys.argv[1]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS SUBBED TO
pub_topic_name = my_name + '/remote_control/moving_state'
partner_name = sys.argv[2]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS PUBLISHING TO
sub_topic_name = partner_name + '/robot/positioning_state'

# Initialize MQTT and connects to the broker
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

def potentiometer_heading():
    adc_reading = adc.read_adc(1)
    return -13 + int(adc_reading / 152)

BUTTON_0_PIN = 16
LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(LED_0_PIN, GPIO.OUT)
past_heading = 0

global current_heading
current_heading = potentiometer_heading()

global button_pressed
button_pressed = GPIO.input(BUTTON_0_PIN)

def rising_edge_callback(BUTTON_0_PIN):
    button_pressed = GPIO.input(BUTTON_0_PIN)
    current_heading = potentiometer_heading()
    remote_payload = {'button_pressed': button_pressed, 'heading': current_heading}
    print("pressed")
    client.publish(pub_topic_name, payload=json.dumps(remote_payload), qos=0, retain=False)

GPIO.add_event_detect(BUTTON_0_PIN, GPIO.RISING, callback=rising_edge_callback, bouncetime=10)
past_button_pressed = GPIO.LOW
try:
    time.sleep(2)
    while True:
        current_heading = potentiometer_heading()
        curr_button_pressed = GPIO.input(BUTTON_0_PIN)
        past_heading = current_heading
        print(f"Current heading: {current_heading}, old : {past_heading}")
        if (button_pressed == True and past_heading != current_heading):
            remote_payload = {'button_pressed': curr_button_pressed, 'heading': current_heading}
            print("heading changed")
            client.publish(pub_topic_name, payload=json.dumps(remote_payload), qos=0, retain=False)
        if (past_button_pressed == GPIO.HIGH and curr_button_pressed == GPIO.LOW):
            remote_payload = {'button_pressed': curr_button_pressed, 'heading': current_heading}
            print("button state changed")
            client.publish(pub_topic_name, payload=json.dumps(remote_payload), qos=0, retain=False) 
        time.sleep(1)
        past_heading = current_heading  
        past_button_pressed = curr_button_pressed
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.cleanup()
    sys.exit()
