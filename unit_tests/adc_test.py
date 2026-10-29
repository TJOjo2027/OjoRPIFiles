import spidev
import adc_utils

device = 0
bus = 0
# Enable SPI
spi = spidev.SpiDev()
spi.open(bus, device)
spi.max_speed_hz = 100000