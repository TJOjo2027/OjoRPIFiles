import sys
sys.path.insert(0, '../utilities')
import adc_utils as adc
import pwm_utils as pwm
import RPi.GPIO as GPIO
import time
import sys

# for PWM cleanup
PWM = None
try:
    BUTTON_0_PIN = 16
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(BUTTON_0_PIN, GPIO.IN, pull_up_down=GPIO.PUD_OFF)
    CHANNEL = 0
    adc.initialize_adc()

    BUTTON_STATE = None
    # while the photoresistor is less than 2.8V and the button is unpressed, do nothing
    while True:
        print("Cover the photosensor and press the push button")
        while True:
            BUTTON_STATE = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
            voltage = adc.adc_to_voltage(adc.read_adc(CHANNEL))
            if (BUTTON_STATE == BUTTON_0_PIN):
                break
                
        # when the specs are satified, confirm the voltage when the photosensor doesn't sense light
        dark_voltage = adc.adc_to_voltage(adc.read_adc(CHANNEL))
        BUTTON_STATE = None

        # allow for button debounce and for the user to remove their finger from the button
        while True:
            BUTTON_STATE = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.FALLING, timeout=1000, bouncetime=10)
            if (BUTTON_STATE == BUTTON_0_PIN):
                break
            time.sleep(0.1)

        print("Shine a flashlight on the photosensor and press the push button")
        # while the photoresistor is greater than 0.5V and the button is unpressed, do nothing
        while True:
            BUTTON_STATE = GPIO.wait_for_edge(BUTTON_0_PIN, GPIO.RISING, timeout=1000, bouncetime=10)
            voltage = adc.adc_to_voltage(adc.read_adc(CHANNEL))
            if (BUTTON_STATE == BUTTON_0_PIN):
                break

        # when the specs are satified, confirm the voltage when light is shining on the photosensor
        light_voltage = adc.adc_to_voltage(adc.read_adc(CHANNEL))

        # advance past calibration if the voltage difference for the states is more than 1.0V
        if (dark_voltage - light_voltage >= 1.00):
            break
        else:
            print("Potentially Bad Reads, calibrate again!")

    print("Reference voltages have been recorded. The test is complete.")

    print("The voltage when the photosensor is covered is: ", dark_voltage, "V")
    print("The voltage when the photosensor is exposed to light is: ", light_voltage, "V")

    time.sleep(3)

    # adjust duty cycle of the PWM to react to lighting

    # calculate the duty cycle based on the range within light to dark
    # LED is off when light (OPEN) is present
    # LED is on when dark (COVERED) is present

    offset = light_voltage
    offset_light_voltage = 0
    offset_dark_voltage = dark_voltage - offset
    voltage_range = offset_dark_voltage

    PWM = pwm.HW_PWM(2000)

    while True:
        curr_voltage = adc.adc_to_voltage(adc.read_adc(CHANNEL)) - offset
        # boundary check to make sure that the voltage is within the previously defined ranges we have set
        if (curr_voltage < offset_light_voltage):
            curr_voltage = offset_light_voltage
        if (curr_voltage > offset_dark_voltage):
            curr_voltage = offset_dark_voltage
        duty_cycle_percent = (curr_voltage / voltage_range) * 100
        PWM.set_duty_cycle(duty_cycle_percent)
        print ("Current voltage: ", curr_voltage + offset, "V, Duty cycle: ", duty_cycle_percent, "%")
        time.sleep(0.001)

except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')

    if PWM is not None:
        PWM.set_duty_cycle(0)

    adc.cleanup()
    GPIO.cleanup()
    sys.exit()