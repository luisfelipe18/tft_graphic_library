import urandom

from common import make_display
from demos import sampler


tft = make_display(profile="adafruit_1_3_240x240")
sampler(tft, urandom)

