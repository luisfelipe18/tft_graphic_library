"""Host smoke test (CPython) for the MicroPython TFT port.

This validates that the API can be imported and core drawing calls execute
without hardware by using fake SPI/Pin objects.
"""

from micropython_tft import TFTGraphics


class FakeSPI:
    def __init__(self):
        self.bytes_written = 0

    def init(self, **_kwargs):
        return None

    def write(self, data):
        self.bytes_written += len(data)


class FakePin:
    OUT = 1

    def __init__(self, *_args, **_kwargs):
        self._v = 0

    def value(self, v=None):
        if v is None:
            return self._v
        self._v = 1 if v else 0
        return self._v


def run():
    spi = FakeSPI()
    tft = TFTGraphics(spi, FakePin(), FakePin(), rst=FakePin(), profile="adafruit_1_44_128x128")
    tft.init_display()
    tft.clear_display()
    tft.display_on()

    tft.move_to(10, 10)
    tft.fore = tft.colour(255, 0, 0)
    tft.draw_rect(30, 20)
    tft.move_to(20, 20)
    tft.fill_circle(10)
    tft.move_to(5, 5)
    tft.plot_text("OK")

    assert spi.bytes_written > 0
    print("Smoke test OK. Bytes written:", spi.bytes_written)


if __name__ == "__main__":
    run()

