import time
import sys
import os
import RPi.GPIO as GPIO
sys.path.insert(0, '../utilities')
import pwm_utils
pwm = pwm_utils.HW_PWM(25000)

# for IoT
import paho.mqtt.client as mqtt
import json

def set_fan_speed(speed_percent):
    # Bound checking for speed_percent to be between 0 and 100
    if speed_percent < 0.0:
        speed_percent = 0.0
    if speed_percent > 100.0:
        speed_percent = 100.0

    # speed_percent is expected to be a float between 0.0 and 100.0
    # no convert that speed_percent to a duty cycle value between 0.0% and 100.0%
    
    duty_cycle = 100.0 - speed_percent  # Invert the speed to due to the circuit logic
    # ex: 26% speed -> 74% duty cycle, 100% speed -> 0% duty cycle, 1% speed -> 99% duty cycle

    pwm.set_duty_cycle(duty_cycle)


# time stamp variable 1
global previous_ts
previous_ts = 0.0

# time stamp variable 2
global current_ts
current_ts = 0.0

# determines the sample, is 0.1 because im taking 10 samples
# because I'm measuring every 1 rev
global sample_rate
sample_rate = 0.1

global time_ts
global time_offset
time_offset = time.time_ns()
time_ts = 0.0

global next_sample_time
next_sample_time = 0.0

global first_tacho_read
first_tacho_read = True

global in_callback
in_callback = False

global hall_pass
hall_pass = False

global rpmList
rpmList = []

def calculate_rpm():
    global previous_ts, current_ts
    period_sec = (current_ts - previous_ts) * 1e-9  # time difference in seconds for 1 rev
    rpm = 60.0 / period_sec  # convert to RPM
    return rpm

def getCurrentTime():
    global time_offset
    return time.time_ns() - time_offset

global my_name
def publishRPM(avg_rpm):
    mqtt_fan_payload = {'rpm_publisher_name': my_name, 'fan_rpm_value': avg_rpm}
    client.publish(pub_topic_name, payload=json.dumps(mqtt_fan_payload), qos=0, retain=False)
    
def tachometer_rising_callback(pin):
    # This function will be called when a rising edge is detected on the tachometer pin
    
    global time_ts, previous_ts, current_ts, next_sample_time, first_tacho_read, in_callback, hall_pass, rpmList

    in_callback = True

    if (first_tacho_read):
            # if this is the first tachometer reading, store the timestamp and return
            previous_ts = getCurrentTime()
            first_tacho_read = False
            return

    # logic to measure every other rising edge
    if (hall_pass == False):
        hall_pass = True
        return

    # set hall pass to false for next callback
    if (hall_pass == True):
        hall_pass = False
    
    time_ts = getCurrentTime()
    # take note of time and see if a sample is needed
    current_ts = getCurrentTime()

    # if the current time is greater than or equal to the next sample time, calculate RPM
    if (time_ts >= next_sample_time):
        rpm = calculate_rpm()
        # push the rpm to a list and then when the size get to 10, average and print to a file
        rpmList.append(rpm)
        # print to the file when the list grows to 10 samples
        if (len(rpmList) >= 10):
            average_rpm = sum(rpmList) / len(rpmList)
            publishRPM(average_rpm)
            rpmList.clear()

        next_sample_time = time_ts + (sample_rate * 1e9)  # convert sample_rate to nanoseconds
    # set current to previous for the next reading
    previous_ts = current_ts
    in_callback = False
    
set_fan_speed(0.0)

TACHO_PIN_22 = 22
GPIO.setmode(GPIO.BOARD)
GPIO.setup(TACHO_PIN_22, GPIO.IN)

GPIO.add_event_detect(TACHO_PIN_22, GPIO.RISING, callback=tachometer_rising_callback)

# this callback runs once when the client connects with the broker
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)

# this callback runs whenever a message is received

global speed_publisher_name
global desired_speed
desired_speed = 0
def on_message(client, userdata, msg):
    global speed_publisher_name, desired_speed
    data = json.loads(msg.payload.decode())
    speed_publisher_name = data["speed_publisher_name"]
    desired_speed = data["desired_speed"]
    print(f"{speed_publisher_name} requested a fan speed of {desired_speed}")

# Read command line arguments and set the publish and subscribe topic names
# based on the command line arguments
numArgs = len(sys.argv)
my_name = sys.argv[1]
pub_topic_name = my_name + '/mqtt_fan/fan_rpm_value'
partner_name = sys.argv[2]
sub_topic_name = partner_name + '/command_center/desired_speed'

# Initialize MQTT and connects to the broker
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

try:
    while True:
        if desired_speed < 0.0:
            print('ERROR: Speed below 0.0')
        elif desired_speed > 100.0:
            print('ERROR: Speed above 100.0')
        else:
            set_fan_speed(desired_speed)
        time.sleep(.01)
except KeyboardInterrupt:
    # allow the call back to finish to prevent seg fault
    while (in_callback == True):
        pass

    # close the file
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    set_fan_speed(0.0)
    sys.exit()
