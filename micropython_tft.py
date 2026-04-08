"""MicroPython port of Technoblogy's Tiny/Compact TFT Graphics libraries.

The API mirrors the original C functions as closely as possible while using
MicroPython's machine.SPI + machine.Pin interfaces.
"""

try:
    from micropython import const
except ImportError:
    def const(value):
        return value

try:
    from time import sleep_ms
except ImportError:
    from time import sleep

    def sleep_ms(ms):
        sleep(ms / 1000)

try:
    from machine import Pin
except ImportError:
    # Host fallback used by local smoke tests.
    class Pin:  # type: ignore[override]
        OUT = 1

        def __init__(self, *_args, **_kwargs):
            self._value = 0

        def value(self, v=None):
            if v is None:
                return self._value
            self._value = 1 if v else 0
            return self._value


CASET = const(0x2A)
RASET = const(0x2B)
RAMWR = const(0x2C)

WHITE = const(0xFFFF)
BLACK = const(0x0000)


DISPLAY_PROFILES = {
    # key: (xsize, ysize, xoff, yoff, invert, rotate, bgr, gc9a01a)
    "adafruit_1_44_128x128": (128, 128, 2, 1, 0, 3, 1, False),
    "aliexpress_1_44_128x128": (128, 128, 2, 1, 0, 3, 1, False),
    "adafruit_0_96_160x80": (160, 80, 0, 24, 0, 6, 0, False),
    "aliexpress_0_96_160x80": (160, 80, 1, 26, 1, 0, 1, False),
    "adafruit_1_8_160x128": (160, 128, 0, 0, 0, 0, 1, False),
    "aliexpress_1_8_160x128_red": (160, 128, 0, 0, 0, 0, 1, False),
    "aliexpress_1_8_160x128_blue": (160, 128, 0, 0, 0, 6, 0, False),
    "adafruit_1_14_240x135": (240, 135, 40, 53, 1, 6, 0, False),
    "aliexpress_1_14_240x135": (240, 135, 40, 52, 1, 0, 0, False),
    "adafruit_1_28_round_240x240": (240, 240, 0, 0, 1, 7, 1, True),
    "aliexpress_1_28_round_240x240_octagonal": (240, 240, 0, 0, 1, 7, 1, True),
    "aliexpress_1_28_round_240x240_round": (240, 240, 0, 0, 1, 7, 1, True),
    "adafruit_1_3_240x240": (240, 240, 0, 80, 1, 5, 0, False),
    "adafruit_1_54_240x240": (240, 240, 0, 80, 1, 5, 0, False),
    "aliexpress_1_54_240x240": (240, 240, 0, 80, 1, 5, 0, False),
    "adafruit_1_9_320x170": (320, 170, 0, 35, 1, 0, 0, False),
    "aliexpress_1_9_320x170": (320, 170, 0, 35, 1, 0, 0, False),
    "adafruit_1_47_320x172": (320, 172, 0, 34, 1, 0, 0, False),
    "aliexpress_1_47_320x172": (320, 172, 0, 34, 1, 0, 0, False),
    "adafruit_2_0_320x240": (320, 240, 0, 0, 1, 6, 0, False),
    "aliexpress_2_0_320x240": (320, 240, 0, 0, 1, 0, 0, False),
    "adafruit_2_2_320x240": (320, 240, 0, 0, 0, 4, 1, False),
    "aliexpress_2_4_320x240": (320, 240, 0, 0, 0, 2, 1, False),
}


_COLMAP1 = bytes((0x3C, 0x00, 0xCD, 0x67, 0x45, 0x45, 0x10, 0x00, 0x00, 0x00))
_COLMAP2 = bytes((0x00, 0x3C, 0x00, 0x00, 0x00, 0x01, 0x54, 0x10, 0x32, 0x98))


# Character table from the original libraries (ASCII 32..127).
CHAR_MAP = (
    b"\x00\x00\x00\x00\x00\x00", b"\x00\x00\x5f\x00\x00\x00", b"\x00\x07\x00\x07\x00\x00",
    b"\x14\x7f\x14\x7f\x14\x00", b"\x24\x2a\x7f\x2a\x12\x00", b"\x23\x13\x08\x64\x62\x00",
    b"\x36\x49\x56\x20\x50\x00", b"\x00\x08\x07\x03\x00\x00", b"\x00\x1c\x22\x41\x00\x00",
    b"\x00\x41\x22\x1c\x00\x00", b"\x2a\x1c\x7f\x1c\x2a\x00", b"\x08\x08\x3e\x08\x08\x00",
    b"\x00\x80\x70\x30\x00\x00", b"\x08\x08\x08\x08\x08\x00", b"\x00\x00\x60\x60\x00\x00",
    b"\x20\x10\x08\x04\x02\x00", b"\x3e\x51\x49\x45\x3e\x00", b"\x00\x42\x7f\x40\x00\x00",
    b"\x72\x49\x49\x49\x46\x00", b"\x21\x41\x49\x4d\x33\x00", b"\x18\x14\x12\x7f\x10\x00",
    b"\x27\x45\x45\x45\x39\x00", b"\x3c\x4a\x49\x49\x31\x00", b"\x41\x21\x11\x09\x07\x00",
    b"\x36\x49\x49\x49\x36\x00", b"\x46\x49\x49\x29\x1e\x00", b"\x00\x00\x14\x00\x00\x00",
    b"\x00\x40\x34\x00\x00\x00", b"\x00\x08\x14\x22\x41\x00", b"\x14\x14\x14\x14\x14\x00",
    b"\x00\x41\x22\x14\x08\x00", b"\x02\x01\x59\x09\x06\x00", b"\x3e\x41\x5d\x59\x4e\x00",
    b"\x7c\x12\x11\x12\x7c\x00", b"\x7f\x49\x49\x49\x36\x00", b"\x3e\x41\x41\x41\x22\x00",
    b"\x7f\x41\x41\x41\x3e\x00", b"\x7f\x49\x49\x49\x41\x00", b"\x7f\x09\x09\x09\x01\x00",
    b"\x3e\x41\x41\x51\x73\x00", b"\x7f\x08\x08\x08\x7f\x00", b"\x00\x41\x7f\x41\x00\x00",
    b"\x20\x40\x41\x3f\x01\x00", b"\x7f\x08\x14\x22\x41\x00", b"\x7f\x40\x40\x40\x40\x00",
    b"\x7f\x02\x1c\x02\x7f\x00", b"\x7f\x04\x08\x10\x7f\x00", b"\x3e\x41\x41\x41\x3e\x00",
    b"\x7f\x09\x09\x09\x06\x00", b"\x3e\x41\x51\x21\x5e\x00", b"\x7f\x09\x19\x29\x46\x00",
    b"\x26\x49\x49\x49\x32\x00", b"\x03\x01\x7f\x01\x03\x00", b"\x3f\x40\x40\x40\x3f\x00",
    b"\x1f\x20\x40\x20\x1f\x00", b"\x3f\x40\x38\x40\x3f\x00", b"\x63\x14\x08\x14\x63\x00",
    b"\x03\x04\x78\x04\x03\x00", b"\x61\x59\x49\x4d\x43\x00", b"\x00\x7f\x41\x41\x41\x00",
    b"\x02\x04\x08\x10\x20\x00", b"\x00\x41\x41\x41\x7f\x00", b"\x04\x02\x01\x02\x04\x00",
    b"\x40\x40\x40\x40\x40\x00", b"\x00\x03\x07\x08\x00\x00", b"\x20\x54\x54\x78\x40\x00",
    b"\x7f\x28\x44\x44\x38\x00", b"\x38\x44\x44\x44\x28\x00", b"\x38\x44\x44\x28\x7f\x00",
    b"\x38\x54\x54\x54\x18\x00", b"\x00\x08\x7e\x09\x02\x00", b"\x18\xa4\xa4\x9c\x78\x00",
    b"\x7f\x08\x04\x04\x78\x00", b"\x00\x44\x7d\x40\x00\x00", b"\x20\x40\x40\x3d\x00\x00",
    b"\x7f\x10\x28\x44\x00\x00", b"\x00\x41\x7f\x40\x00\x00", b"\x7c\x04\x78\x04\x78\x00",
    b"\x7c\x08\x04\x04\x78\x00", b"\x38\x44\x44\x44\x38\x00", b"\xfc\x18\x24\x24\x18\x00",
    b"\x18\x24\x24\x18\xfc\x00", b"\x7c\x08\x04\x04\x08\x00", b"\x48\x54\x54\x54\x24\x00",
    b"\x04\x04\x3f\x44\x24\x00", b"\x3c\x40\x40\x20\x7c\x00", b"\x1c\x20\x40\x20\x1c\x00",
    b"\x3c\x40\x30\x40\x3c\x00", b"\x44\x28\x10\x28\x44\x00", b"\x4c\x90\x90\x90\x7c\x00",
    b"\x44\x64\x54\x4c\x44\x00", b"\x00\x08\x36\x41\x00\x00", b"\x00\x00\x77\x00\x00\x00",
    b"\x00\x41\x36\x08\x00\x00", b"\x00\x06\x09\x06\x00\x00", b"\xff\xff\xff\xff\xff\x00",
)


class TFTGraphics:
    def __init__(
        self,
        spi,
        cs,
        dc,
        rst=None,
        profile="adafruit_1_3_240x240",
        init_spi=False,
        spi_baudrate=40_000_000,
    ):
        if profile not in DISPLAY_PROFILES:
            raise ValueError("Unknown profile: %s" % profile)

        self.spi = spi
        self.cs = cs if isinstance(cs, Pin) else Pin(cs, Pin.OUT)
        self.dc = dc if isinstance(dc, Pin) else Pin(dc, Pin.OUT)
        self.rst = rst if (rst is None or isinstance(rst, Pin)) else Pin(rst, Pin.OUT)

        p = DISPLAY_PROFILES[profile]
        self.xsize, self.ysize, self.xoff, self.yoff, self.invert, self.rotate, self.bgr, self.gc9a01a = p

        self.xpos = 0
        self.ypos = 0
        self.fore = WHITE
        self.back = BLACK
        self.scale = 1

        self._cmd = bytearray(1)

        if init_spi and hasattr(self.spi, "init"):
            self.spi.init(baudrate=spi_baudrate, polarity=0, phase=0)

        self.cs.value(1)
        self.dc.value(1)
        if self.rst is not None:
            self.rst.value(1)

    @staticmethod
    def colour(r, g, b):
        return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

    def _command(self, c):
        self.dc.value(0)
        self._cmd[0] = c
        self.spi.write(self._cmd)
        self.dc.value(1)

    def _data(self, data):
        if isinstance(data, int):
            self._cmd[0] = data & 0xFF
            self.spi.write(self._cmd)
        else:
            self.spi.write(data)

    def _command2(self, c, d1, d2):
        self._command(c)
        self._data(bytes((d1 >> 8, d1 & 0xFF, d2 >> 8, d2 & 0xFF)))

    def _commandn(self, c, data):
        self._command(c)
        self._data(data)

    def init_display(self):
        if self.rst is not None:
            self.rst.value(0)
            sleep_ms(20)
            self.rst.value(1)
            sleep_ms(20)

        self.cs.value(0)
        self._command(0x01)
        self.cs.value(1)
        sleep_ms(250)

        self.cs.value(0)
        if self.gc9a01a:
            self._command(0xFE)
            self._command(0xEF)
            self._command(0xC3)
            self._data(0x13)
            self._command(0xC4)
            self._data(0x13)
            self._command(0xC9)
            self._data(0x22)
            self._commandn(0x66, _COLMAP1)
            self._commandn(0x67, _COLMAP2)

        self._command(0x36)
        self._data((self.rotate << 5) | (self.bgr << 3))
        self._command(0x3A)
        self._data(0x55)
        self._command(0x20 + self.invert)
        self._command(0x11)
        sleep_ms(150)
        self.cs.value(1)

    def display_on(self):
        self.cs.value(0)
        self._command(0x29)
        sleep_ms(150)
        self.cs.value(1)

    def _set_window(self, x0, y0, x1, y1):
        self._command2(CASET, self.yoff + y0, self.yoff + y1)
        self._command2(RASET, self.xoff + x0, self.xoff + x1)
        self._command(RAMWR)

    def clear_display(self):
        self.move_to(0, 0)
        self.fore = BLACK
        self.fill_rect(self.xsize, self.ysize)

    def move_to(self, x, y):
        self.xpos = int(x)
        self.ypos = int(y)

    def move_by(self, x, y):
        self.move_to(self.xpos + int(x), self.ypos + int(y))

    def plot_point(self, x, y):
        if x < 0 or y < 0 or x >= self.xsize or y >= self.ysize:
            return
        self.cs.value(0)
        self._set_window(x, y, x, y)
        self._data(bytes((self.fore >> 8, self.fore & 0xFF)))
        self.cs.value(1)

    def draw_to(self, x, y):
        x = int(x)
        y = int(y)
        dx = abs(x - self.xpos)
        dy = abs(y - self.ypos)
        sx = 1 if self.xpos < x else -1
        sy = 1 if self.ypos < y else -1
        err = dx - dy
        while True:
            self.plot_point(self.xpos, self.ypos)
            if self.xpos == x and self.ypos == y:
                return
            e2 = err << 1
            if e2 > -dy:
                err -= dy
                self.xpos += sx
            if e2 < dx:
                err += dx
                self.ypos += sy

    def draw_by(self, x, y):
        self.draw_to(self.xpos + int(x), self.ypos + int(y))

    def fill_rect(self, w, h):
        w = int(w)
        h = int(h)
        if w <= 0 or h <= 0:
            return

        x0 = self.xpos
        y0 = self.ypos
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        if x1 < 0 or y1 < 0 or x0 >= self.xsize or y0 >= self.ysize:
            return

        # Clip to display bounds.
        if x0 < 0:
            x0 = 0
        if y0 < 0:
            y0 = 0
        if x1 >= self.xsize:
            x1 = self.xsize - 1
        if y1 >= self.ysize:
            y1 = self.ysize - 1

        pixels = (x1 - x0 + 1) * (y1 - y0 + 1)
        hi = self.fore >> 8
        lo = self.fore & 0xFF
        chunk = bytes((hi, lo)) * 64

        self.cs.value(0)
        self._set_window(x0, y0, x1, y1)
        while pixels >= 64:
            self._data(chunk)
            pixels -= 64
        if pixels:
            self._data(bytes((hi, lo)) * pixels)
        self.cs.value(1)

    def draw_rect(self, w, h):
        x0, y0 = self.xpos, self.ypos
        self.fill_rect(w - 1, 1)
        self.move_to(x0, y0 + 1)
        self.fill_rect(1, h - 1)
        self.move_to(x0 + 1, y0 + h - 1)
        self.fill_rect(w - 1, 1)
        self.move_to(x0 + w - 1, y0)
        self.fill_rect(1, h - 1)
        self.xpos, self.ypos = x0, y0

    def draw_circle(self, radius):
        x0, y0 = self.xpos, self.ypos
        x = int(radius)
        y = 0
        err = 1 - x
        while x >= y:
            self.plot_point(x0 - x, y0 + y)
            self.plot_point(x0 + x, y0 + y)
            self.plot_point(x0 - y, y0 + x)
            self.plot_point(x0 + y, y0 + x)
            self.plot_point(x0 - y, y0 - x)
            self.plot_point(x0 + y, y0 - x)
            self.plot_point(x0 - x, y0 - y)
            self.plot_point(x0 + x, y0 - y)
            y += 1
            if err < 0:
                err += 2 * y + 1
            else:
                x -= 1
                err += 2 * (y - x) + 1

    def fill_circle(self, radius):
        x0, y0 = self.xpos, self.ypos
        x = int(radius)
        y = 0
        err = 1 - x
        while x >= y:
            self.move_to(x0 - x, y0 + y)
            self.fill_rect(x << 1, 1)
            self.move_to(x0 - y, y0 + x)
            self.fill_rect(y << 1, 1)
            self.move_to(x0 - y, y0 - x)
            self.fill_rect(y << 1, 1)
            self.move_to(x0 - x, y0 - y)
            self.fill_rect(x << 1, 1)
            y += 1
            if err < 0:
                err += 2 * y + 1
            else:
                x -= 1
                err += 2 * (y - x) + 1
        self.xpos, self.ypos = x0, y0

    def draw_triangle(self, x1, y1, x2, y2):
        x0, y0 = self.xpos, self.ypos
        self.draw_to(x1, y1)
        self.draw_to(x2, y2)
        self.draw_to(x0, y0)

    def draw_triangle_by(self, x1, y1, x2, y2):
        self.draw_triangle(self.xpos + x1, self.ypos + y1, self.xpos + x1 + x2, self.ypos + y1 + y2)

    def fill_triangle(self, x1, y1, x2, y2):
        x0, y0 = self.xpos, self.ypos
        self._fill_poly4(x0, y0, x1, y1, x2, y2, x2, y2)
        self.xpos, self.ypos = x0, y0

    def fill_triangle_by(self, x1, y1, x2, y2):
        self.fill_triangle(self.xpos + x1, self.ypos + y1, self.xpos + x1 + x2, self.ypos + y1 + y2)

    def draw_quad(self, x1, y1, x2, y2, x3, y3):
        x0, y0 = self.xpos, self.ypos
        self.draw_to(x1, y1)
        self.draw_to(x2, y2)
        self.draw_to(x3, y3)
        self.draw_to(x0, y0)

    def draw_quad_by(self, x1, y1, x2, y2, x3, y3):
        self.draw_quad(
            self.xpos + x1,
            self.ypos + y1,
            self.xpos + x1 + x2,
            self.ypos + y1 + y2,
            self.xpos + x1 + x2 + x3,
            self.ypos + y1 + y2 + y3,
        )

    def fill_quad(self, x1, y1, x2, y2, x3, y3):
        x0, y0 = self.xpos, self.ypos
        self._fill_poly4(x0, y0, x1, y1, x2, y2, x3, y3)
        self.xpos, self.ypos = x0, y0

    def fill_quad_by(self, x1, y1, x2, y2, x3, y3):
        self.fill_quad(
            self.xpos + x1,
            self.ypos + y1,
            self.xpos + x1 + x2,
            self.ypos + y1 + y2,
            self.xpos + x1 + x2 + x3,
            self.ypos + y1 + y2 + y3,
        )

    @staticmethod
    def _interp(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) // (yb - ya)

    def _fill_poly4(self, x0, y0, x1, y1, x2, y2, x3, y3):
        pts = [[x0, y0], [x1, y1], [x2, y2], [x3, y3]]
        pts.sort(key=lambda p: p[1])
        x0, y0 = pts[0]
        x1, y1 = pts[1]
        x2, y2 = pts[2]
        x3, y3 = pts[3]

        if y3 == y0:
            return

        x4 = self._interp(x0, y0, x3, y3, y1)
        x5 = self._interp(x0, y0, x3, y3, y2)

        if ((x5 > x2) and (x4 > x1)) or ((x5 <= x2) and (x4 <= x1)):
            x2, x5 = x5, x2
        else:
            x4 = self._interp(x0, y0, x2, y2, y1)
            x5 = self._interp(x1, y1, x3, y3, y2)

        y = y0
        while y <= y1:
            a = self._interp(x0, y0, x4, y1, y)
            b = self._interp(x0, y0, x1, y1, y)
            if a > b:
                a, b = b, a
            self.move_to(a, y)
            self.fill_rect(b - a + 1, 1)
            y += 1

        while y <= y2:
            a = self._interp(x4, y1, x2, y2, y)
            b = self._interp(x1, y1, x5, y2, y)
            if a > b:
                a, b = b, a
            self.move_to(a, y)
            self.fill_rect(b - a + 1, 1)
            y += 1

        while y <= y3:
            a = self._interp(x2, y2, x3, y3, y)
            b = self._interp(x5, y2, x3, y3, y)
            if a > b:
                a, b = b, a
            self.move_to(a, y)
            self.fill_rect(b - a + 1, 1)
            y += 1

    def plot_char(self, c):
        if not c:
            return
        idx = ord(c[0]) - 32
        if idx < 0 or idx >= len(CHAR_MAP):
            idx = len(CHAR_MAP) - 1

        width = 6 * self.scale
        height = 8 * self.scale
        self.cs.value(0)
        self._set_window(self.xpos, self.ypos, self.xpos + width - 1, self.ypos + height - 1)

        hi_fg, lo_fg = self.fore >> 8, self.fore & 0xFF
        hi_bg, lo_bg = self.back >> 8, self.back & 0xFF
        glyph = CHAR_MAP[idx]

        for xx in range(6):
            bits = glyph[xx]
            for _xr in range(self.scale):
                for yy in range(8):
                    on = (bits >> (7 - yy)) & 1
                    if on:
                        pair = bytes((hi_fg, lo_fg))
                    else:
                        pair = bytes((hi_bg, lo_bg))
                    self._data(pair * self.scale)

        self.cs.value(1)
        self.xpos += width

    def plot_chars(self, s):
        for ch in s:
            self.plot_char(ch)

    def plot_text(self, s):
        self.plot_chars(s)

    def plot_int(self, n):
        if n < 0:
            self.plot_char("-")
            n = -n
        lead = False
        for d in (10000, 1000, 100, 10, 1):
            j = (n // d) % 10
            if j != 0 or lead or d == 1:
                self.plot_char(chr(j + 48))
                lead = True

    def test_chart(self):
        if self.gc9a01a:
            self.move_to(self.xsize // 2, self.ysize // 2)
            self.draw_circle(self.xsize // 2 - 1)
        else:
            self.move_to(0, 0)
            self.draw_rect(self.xsize, self.ysize)
        old_scale = self.scale
        old_fore = self.fore
        self.scale = 8
        self.fore = self.colour(255, 0, 0)
        self.move_to((self.xsize - 40) // 2, (self.ysize - 64) // 2)
        self.plot_char("F")
        self.scale = old_scale
        self.fore = old_fore

    # Arduino-style aliases for easy migration.
    Colour = colour
    InitDisplay = init_display
    DisplayOn = display_on
    ClearDisplay = clear_display
    MoveTo = move_to
    MoveBy = move_by
    PlotPoint = plot_point
    DrawTo = draw_to
    DrawBy = draw_by
    DrawRect = draw_rect
    FillRect = fill_rect
    DrawCircle = draw_circle
    FillCircle = fill_circle
    DrawTriangle = draw_triangle
    DrawTriangleBy = draw_triangle_by
    FillTriangle = fill_triangle
    FillTriangleBy = fill_triangle_by
    DrawQuad = draw_quad
    DrawQuadBy = draw_quad_by
    FillQuad = fill_quad
    FillQuadBy = fill_quad_by
    PlotChar = plot_char
    PlotChars = plot_chars
    PlotText = plot_text
    PlotInt = plot_int
    TestChart = test_chart

