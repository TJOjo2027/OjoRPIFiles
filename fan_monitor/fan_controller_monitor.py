# Importing libraries
import time
import sys
import os
import RPi.GPIO as GPIO
sys.path.insert(0, '../utilities')
import pwm_utils
pwm = pwm_utils.HW_PWM(25000)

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

# system time variable (so that time_ts can start from 0 ns)
global time_ts
global time_offset
time_offset = time.time_ns()
time_ts = 0.0

# sampling variable
global next_sample_time
next_sample_time = 0.0

# boolean to determine the first tachometer rising edge
global first_tacho_read
first_tacho_read = True

# boolean for callback to prevent seg fault
global in_callback
in_callback = False

# boolean to check every other rising edge of the tachometer
global hall_pass
hall_pass = False

# global file variable for opening the file that is being written to
global rpmFile
rpmFile = open("rpm_value_file.txt", "w")

# gloabl list that holds the rpm values
global rpmList
rpmList = []

# function for converting duty cycle to fan speed and setting the fan speed
# based on the desired speed ( uses pwm_utils' set_duty_cycle() )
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

# function to calculate the RPM given the correct period of the tachometer signal
def calculate_rpm():
    global previous_ts, current_ts
    period_sec = (current_ts - previous_ts) * 1e-9  # time difference in seconds for 1 rev
    rpm = 60.0 / period_sec  # convert to RPM
    return rpm

# calcualtes the current time to use for timestamps
def getCurrentTime():
    global time_offset
    return time.time_ns() - time_offset

# function to print the average RPM values to the file
def printRPMtoFile(avg_rpm):
    global rpmFile
    rpmFile.write(f"Fan is spinning at {avg_rpm} RPM\n")
    rpmFile.flush()

# interrupt callback function for the tachometer, assigns and manages current and previous time stamps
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
            printRPMtoFile(average_rpm)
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

try:
    while True:
        speed_value = float(input("Enter desired fan speed (0.0 to 100.0): "))
        if speed_value < 0.0:
            print('ERROR: Speed below 0.0')
        elif speed_value > 100.0:
            print('ERROR: Speed above 100.0')
        else:
            set_fan_speed(speed_value)
        time.sleep(.01)
except KeyboardInterrupt:
    # allow the call back to finish to prevent seg fault
    while (in_callback == True):
        pass

    # close the file
    rpmFile.close()
    
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    set_fan_speed(0.0)
    sys.exit()
