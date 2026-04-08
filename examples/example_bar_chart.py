import urandom

from common import make_display
from demos import bar_chart


tft = make_display(profile="adafruit_1_3_240x240")
bar_chart(tft, urandom)

