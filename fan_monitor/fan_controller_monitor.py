import time
import sys
import os
import RPi.GPIO as GPIO
sys.path.insert(0, '../utilities')
import pwm_utils
pwm = pwm_utils.HW_PWM(25000)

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

# determines the sample, is 0.05 because im taking 20 samples
# because I'm measuring every 1/2 rev
global sample_rate
sample_rate = 0.05

global time_ts
global time_offset
time_offset = time.time_ns()
time_ts = 0.0

global next_sample_time
next_sample_time = 0.0

global first_tacho_read
first_tacho_read = True

def calculate_rpm():
    global previous_ts, current_ts
    period_sec = (current_ts - previous_ts) * 1e-9 * 2.0  # time difference in seconds for 1 rev
    rpm = 60.0 / period_sec  # convert to RPM
    return rpm

def getCurrentTime():
    global time_offset
    return time.time_ns() - time_offset
    
def tachometer_rising_callback(pin):
    # This function will be called when a rising edge is detected on the tachometer pin
    
    ###########################################################################################
    # TO DO: use the sample variable in order to grab the rpm value at a certain point in time!
    ###########################################################################################
    
    global time_ts, previous_ts, current_ts, next_sample_time, first_tacho_read
    time_ts = getCurrentTime()
    # take note of time and see if a sample is needed
    if (time_ts >= next_sample_time):
        current_ts = time_ts
        # if the current time is greater than or equal to the next sample time, calculate RPM
        rpm = calculate_rpm()
        print(f"Calculated RPM: {rpm}")
        # set current to previous for the next reading
        previous_ts = current_ts
        next_sample_time = current_ts + (sample_rate * 1e9)  # convert sample_rate to nanoseconds

    if (first_tacho_read):
        # if this is the first tachometer reading, store the timestamp and return
        previous_ts = getCurrentTime()
        first_tacho_read = False
        return
    
set_fan_speed(0.0)

TACHO_PIN_22 = 22
GPIO.setmode(GPIO.BOARD)
GPIO.setup(TACHO_PIN_22, GPIO.IN)

GPIO.add_event_detect(TACHO_PIN_22, GPIO.RISING, callback=tachometer_rising_callback)

try:
    while True:
        speed_value = float(input("Enter desired fan speed (0.0 to 100.0): "))
        set_fan_speed(speed_value)
        if speed_value < 0.0:
            print('ERROR: Speed below 0.0')
        if speed_value > 100.0:
            print('ERROR: Speed above 100.0')
        time.sleep(.01)
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    set_fan_speed(0.0)
    sys.exit()
