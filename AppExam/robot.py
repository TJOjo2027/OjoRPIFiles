import time
import sys
import paho.mqtt.client as mqtt
import json
import math
import spidev
sys.path.insert(0, '../utilities')
import adc_utils as adc
adc.initialize_adc()
import RPi.GPIO as GPIO

# this callback runs once when the client connects with the broker
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)

global button_pressed
button_pressed = False
global direction_value
direction_value = -13

# this callback runs whenever a message is received
def on_message(client, userdata, msg):
    global button_pressed, direction_value
    data = json.loads(msg.payload.decode())
    # TO DO -> CHANGE THIS BELOW BASED ON DATA TRANSFERED
    # TO DO -> MAKE THE STUFF INSIDE DATA BASED ON THE STUFF FROM THE OTHER PUBLISHER'S PAYLOAD
    button_pressed = data["button_pressed"]
    direction_value = data["direction_value"]

# Read command line arguments and set the publish and subscribe topic names
# based on the command line arguments
numArgs = len(sys.argv)
my_name = sys.argv[1]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS SUBBED TO
pub_topic_name = my_name + '/robot/position_update'
partner_name = sys.argv[2]
# TO DO -> CHANGE THE TOPIC STRING BASED ON THE TOPIC NAME THE OTHER IS PUBLISHING TO
sub_topic_name = partner_name + '/remote_control/remote_control_update'

# Initialize MQTT and connects to the broker
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

global x_position
x_position = 0.0
global y_position
y_position = 0.0
global heading_deg
heading_deg = 0.0

def heading_degree():
    global heading_deg
    heading_deg = 135 - (10 * abs(-13 - direction_value))
    if (heading_deg < 0):
        heading_deg += 360

def calculate_pos():
    global x_position, y_position, heading_deg
    if button_pressed:
        x_position += 0.05 * math.cos(math.radians(heading_deg))
        y_position += 0.05 * math.sin(math.radians(heading_deg))

LED_0_PIN = 18
GPIO.setmode(GPIO.BOARD)
GPIO.setup(LED_0_PIN, GPIO.OUT)

try:
    time.sleep(2)
    while True:
        # read the light sensor
        if (adc.adc_to_voltage(adc.read_adc(0)) > 1.65):
            GPIO.output(LED_0_PIN, GPIO.HIGH)
        else:
            GPIO.output(LED_0_PIN, GPIO.LOW)
            
        if (button_pressed == True):
            heading_degree()
            calculate_pos()
            # send to the remote control if the robot is moving 
            robot_payload = {'x_position': x_position, 'y_position': y_position, 'heading': heading_deg}
            client.publish(pub_topic_name, payload=json.dumps(robot_payload), qos=0, retain=False)
        time.sleep(0.1)
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    GPIO.output(LED_0_PIN, GPIO.LOW)
    GPIO.cleanup()
    adc.cleanup()
    sys.exit()
