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
def read_adc():
    mosi_data = [0x06, 0x00, 0x00]
    miso_data = spi.xfer(mosi_data.copy())

    read_adc = miso_data[2] + ((miso_data[1] & 0x0F) << 8)
    return read_adc

# make cleanup function
def cleanup():
    spi.close()