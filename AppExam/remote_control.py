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
    x_position = data["x_position"]
    y_position = data["y_position"]
    heading = data["heading"]
    print(f"{x_position} {y_position} {heading}")

# Read command line arguments and set the publish and subscribe topic names
# based on the command line arguments
numArgs = len(sys.argv)
my_name = sys.argv[1]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS SUBBED TO
pub_topic_name = my_name + '/remote_control/remote_control_update'
partner_name = sys.argv[2]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS PUBLISHING TO
sub_topic_name = partner_name + '/robot/position_update'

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
GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_0_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
past_heading = 0
past_button_pressed = GPIO.LOW

global current_heading
current_heading = potentiometer_heading()

global button_pressed
button_pressed = GPIO.input(BUTTON_0_PIN)

try:
    while True:
        current_heading = potentiometer_heading()
        curr_button_pressed = GPIO.input(BUTTON_0_PIN)
        # gather cases for publishing

        # for when the button read a rising edge
        rising_edge_case = curr_button_pressed is GPIO.HIGH and past_button_pressed is GPIO.LOW
        # for when the button read a falling edge
        falling_edge_case = curr_button_pressed is GPIO.LOW and past_button_pressed is GPIO.HIGH
        # for when the button is pressed and the pot is changing
        pressed_and_changing = curr_button_pressed is GPIO.HIGH and current_heading is not past_button_pressed
        if (rising_edge_case or falling_edge_case or pressed_and_changing):
            remote_payload = {'button_pressed': curr_button_pressed, 'direction_value': current_heading}
            client.publish(pub_topic_name, payload=json.dumps(remote_payload), qos=0, retain=False)
        time.sleep(0.1)
        past_heading = current_heading
        past_button_pressed = curr_button_pressed
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.cleanup()
    adc.cleanup()
    sys.exit()
