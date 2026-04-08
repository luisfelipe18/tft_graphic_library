from micropython_tft import WHITE


def bar_chart(tft, urandom):
    x0 = 0
    y0 = 0
    w = tft.xsize
    h = tft.ysize
    x1 = 15
    y1 = 11

    tft.move_to(x0 + (w - x1 - 90) // 2 + x1, y0 + h - 8)
    tft.plot_text("Sensor Readings")

    xinc = (w - x1) // 20
    tft.move_to(x0 + x1, y0 + y1)
    tft.draw_to(x0 + w - 1, y0 + y1)

    for i in range(0, 21, 4):
        mark = x1 + i * xinc
        tft.move_to(x0 + mark, y0 + y1)
        tft.draw_to(x0 + mark, y0 + y1 - 2)

        if i != 20:
            bar = (xinc * 4) // 3
            for b in (2, 1, 0):
                tft.fore = tft.colour(255, 127 * b, 0)
                height = 5 + (urandom.getrandbits(16) % max(1, (h - y1 - 20)))
                tft.move_to(x0 + mark + bar * b - b + 1, y0 + y1 + 1)
                tft.fill_rect(bar, height)
            tft.fore = WHITE

        tft.move_to(x0 + mark - (7 if i > 9 else 3), y0 + y1 - 11)
        tft.plot_int(i)

    yinc = (h - y1) // 20
    tft.move_to(x0 + x1, y0 + y1)
    tft.draw_to(x0 + x1, y0 + h - 1)
    for i in range(0, 21, 5):
        mark = y1 + i * yinc
        tft.move_to(x0 + x1, y0 + mark)
        tft.draw_to(x0 + x1 - 2, y0 + mark)
        tft.move_to(x0 + x1 - (15 if i > 9 else 9), y0 + mark - 4)
        tft.plot_int(i)


def sampler(tft, urandom):
    c = 120
    tft.fore = tft.colour(255, 255, 0)
    tft.move_to(c - 108, c - 54)
    tft.draw_rect(216, 108)
    tft.move_to(c - 54, c - 108)
    tft.draw_rect(108, 216)
    tft.move_to(c - 108, c)
    tft.draw_by(215, 0)
    tft.move_to(c, c - 108)
    tft.draw_by(0, 215)
    tft.fore = WHITE

    def centred(x, y, text):
        tft.move_to(x - len(text) * 3, y)
        tft.plot_text(text)

    centred(c - 27, c + 97, "Points")
    centred(c + 27, c + 97, "Line")
    labels = ("Circle", "Rect", "Triangle", "Quad")
    for i, text in enumerate(labels):
        centred(c - 81 + i * 54, c + 43, text)
        centred(c - 81 + i * 54, c - 11, text)

    centred(c - 27, c - 65, "Char")
    centred(c + 27, c - 65, "Integer")

    j = 0
    for i in range(c - 40, c - 14):
        tft.plot_point(i, c + 77 + j)
        j += (urandom.getrandbits(8) % 5) - 2

    tft.move_to(c + 7, c + 61)
    tft.draw_by(33, 33)
    tft.move_to(c - 81, c + 23)
    tft.draw_circle(15)
    tft.move_to(c - 40, c + 10)
    tft.draw_rect(27, 27)
    tft.move_to(c + 10, c + 10)
    tft.draw_triangle_by(17, 30, 17, -17)
    tft.move_to(c + 64, c + 22)
    tft.draw_quad_by(16, 16, 16, -16, -16, -16)

    tft.fore = tft.colour(255, 64, 64)
    tft.move_to(c - 81, c - 31)
    tft.fill_circle(15)
    tft.fore = tft.colour(255, 0, 255)
    tft.move_to(c - 40, c - 44)
    tft.fill_rect(27, 27)
    tft.fore = tft.colour(0, 128, 255)
    tft.move_to(c + 10, c - 44)
    tft.fill_triangle_by(17, 30, 17, -17)
    tft.fore = tft.colour(255, 128, 0)
    tft.move_to(c + 64, c - 32)
    tft.fill_quad_by(16, 16, 16, -16, -16, -16)

    tft.fore = tft.colour(255, 0, 0)
    tft.move_to(c - 34, c - 100)
    tft.scale = 3
    tft.plot_char("Q")
    tft.scale = 1

    tft.fore = tft.colour(0, 255, 0)
    tft.move_to(c + 8, c - 94)
    tft.scale = 2
    tft.plot_int(765)
    tft.scale = 1

