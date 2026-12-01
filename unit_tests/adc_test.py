import time
import spidev
import sys
sys.path.insert(0, '../utilities')
import adc_utils
vref = 3.3
adc_utils.initialize_adc()
# Report the channel voltage to the terminal

try:
    while True:
        channel = int(input("Enter ADC channel (0 or 1): "))
        adc_value = adc_utils.read_adc(channel)
        print('adc = ', adc_value)
        # TODO: Calculate and print voltage based on the ADC value
        voltage = (adc_value) * (vref / 4095)  # Assuming a 12-bit ADC
        print('Voltage = ', voltage, 'V')
        
        time.sleep(0.2)
except KeyboardInterrupt:
    print('Closing SPI')
    adc_utils.cleanup()