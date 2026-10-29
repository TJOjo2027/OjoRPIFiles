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
        adc_value = adc_utils.read_adc()
        print('adc = ', adc_value)
        # TODO: Calculate and print voltage based on the ADC value
        
        time.sleep(0.2)
except KeyboardInterrupt:
    print('Closing SPI')
    spidev.close()