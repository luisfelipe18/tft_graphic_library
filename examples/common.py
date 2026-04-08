from machine import Pin, SPI

from micropython_tft import TFTGraphics


# Raspberry Pi Pico / Pico W default SPI0 wiring:
# SCK  -> GP18
# MOSI -> GP19
# CS   -> GP17
# DC   -> GP20
# RST  -> GP21 (optional)
def make_display(profile="adafruit_1_3_240x240"):
    spi = SPI(0, baudrate=40_000_000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(19))
    tft = TFTGraphics(spi=spi, cs=Pin(17, Pin.OUT), dc=Pin(20, Pin.OUT), rst=Pin(21, Pin.OUT), profile=profile)
    tft.init_display()
    tft.clear_display()
    tft.display_on()
    return tft

