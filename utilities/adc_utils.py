import spidev

# make init adc
def initialize_adc():
    device = 0
    bus = 0
    # Enable SPI
    global spi
    spi = spidev.SpiDev()
    spi.open(bus, device)
    spi.max_speed_hz = 100000

# make read_adc
def read_adc(channel):
    if (channel == 0):
        mosi_data = [0x06, 0x00, 0x00]
    elif (channel == 1):
        mosi_data = [0x06, 0x40, 0x00]
    else:
        print("Invalid channel. Please select channel 0 or 1.")
        return
    miso_data = spi.xfer(mosi_data.copy())
    read_adc = ((miso_data[1] & 0x0F) << 8) + miso_data[2]
    return read_adc

# make cleanup function
def cleanup():
    spi.close()

# conversion function to convert ADC value to voltage
def adc_to_voltage(adc_value, vref=3.3):
    # Assuming a 12-bit ADC
    voltage = (adc_value / 4095) * vref
    return voltage
