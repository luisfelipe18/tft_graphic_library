# MicroPython TFT Graphics Library (Port de Technoblogy)

Port a MicroPython de las librerias **Tiny TFT Graphics Library** y **Compact TFT Graphics Library** de Technoblogy.

Este proyecto toma como referencia:
- https://github.com/technoblogy/compact-tft-graphics-library/tree/main
- https://github.com/technoblogy/tiny-tft-graphics-library/blob/main/TinyTFTGraphicsLibrary.ino
- http://www.technoblogy.com/show?5N9Y

La API intenta mantener los mismos nombres y comportamiento (incluye alias estilo Arduino como `MoveTo`, `DrawTo`, `FillRect`, etc.), pero en formato orientado a objetos para MicroPython.

## Caracteristicas

- Soporte para controladores **ST7735 / ST7789 / ILI9340/ILI9341 / GC9A01A**.
- Perfiles preconfigurados para displays Adafruit y AliExpress (128x128 a 320x240, incluyendo round 240x240).
- Primitivas graficas:
  - puntos, lineas, rectangulos, circulos
  - triangulos y cuadrilateros (outline y fill)
  - texto 5x7 con escala (`scale`)
- Colores RGB888 convertidos a RGB565 (`colour(r, g, b)`).
- Alias compatibles con el estilo C original.

## Estructura del proyecto

- `micropython_tft.py`: driver + API grafica principal.
- `examples/common.py`: helper para inicializar SPI/Pines (Pico/Pico W).
- `examples/demos.py`: demos equivalentes (bar chart y sampler).
- `examples/example_test_chart.py`: test de orientacion y borde.
- `examples/example_bar_chart.py`: demo de barras.
- `examples/example_sampler.py`: demo de primitives.
- `tests_smoke.py`: prueba local en CPython con SPI/Pin falsos.
- `main.py`: runner local para ejecutar `tests_smoke.py`.

## Wiring (SPI)

Segun el PDF original, estas pantallas son **SPI** aunque algunos pines aparezcan como `SCL`/`SDA`.

### Pines tipicos del display

- `VCC` (o `VIN`) -> 3V3/5V segun modulo
- `GND` -> GND
- `SCK` (o `SCL`) -> SPI SCK
- `MOSI` (o `SDA`/`SI`) -> SPI MOSI
- `CS` (o `TCS`) -> GPIO salida
- `DC` (o `A0`, `D/C`) -> GPIO salida
- `RST` -> GPIO salida (opcional pero recomendado)
- `BL` / `LITE` -> 3V3 o pin PWM (si quieres controlar brillo)

### Ejemplo: Raspberry Pi Pico / Pico W (SPI0)

Configuracion usada en `examples/common.py`:

- `SCK` -> `GP18`
- `MOSI` -> `GP19`
- `CS` -> `GP17`
- `DC` -> `GP20`
- `RST` -> `GP21`
- `VCC` -> `3V3(OUT)`
- `GND` -> `GND`

> Nota: para pantallas AliExpress normalmente conviene logica a **3.3V**.

### Ejemplo: ESP32 (sugerido)

Puedes usar VSPI por ejemplo:

- `SCK` -> `GPIO18`
- `MOSI` -> `GPIO23`
- `CS` -> `GPIO5`
- `DC` -> `GPIO16`
- `RST` -> `GPIO17`

Y crear el objeto asi:

```python
from machine import Pin, SPI
from micropython_tft import TFTGraphics

spi = SPI(2, baudrate=40_000_000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(23))
tft = TFTGraphics(spi=spi, cs=Pin(5, Pin.OUT), dc=Pin(16, Pin.OUT), rst=Pin(17, Pin.OUT), profile="adafruit_1_3_240x240")

tft.init_display()
tft.clear_display()
tft.display_on()
```

## Instalacion en MicroPython

Copia al dispositivo al menos:
- `micropython_tft.py`
- el script de ejemplo que quieras ejecutar

Con `mpremote` (ejemplo):

```bash
mpremote connect auto fs cp micropython_tft.py :micropython_tft.py
mpremote connect auto fs cp examples/example_test_chart.py :main.py
mpremote connect auto reset
```

Si usas `example_bar_chart.py` o `example_sampler.py`, copia tambien:

```bash
mpremote connect auto fs cp examples/common.py :common.py
mpremote connect auto fs cp examples/demos.py :demos.py
mpremote connect auto fs cp examples/example_bar_chart.py :main.py
mpremote connect auto reset
```

## Configuracion de display (profiles)

El constructor usa `profile="..."` con entradas de `DISPLAY_PROFILES`.

Ejemplos de perfiles:

- `adafruit_1_44_128x128`
- `adafruit_0_96_160x80`
- `adafruit_1_8_160x128`
- `adafruit_1_14_240x135`
- `adafruit_1_28_round_240x240`
- `adafruit_1_3_240x240`
- `adafruit_1_54_240x240`
- `adafruit_1_9_320x170`
- `adafruit_2_0_320x240`
- `adafruit_2_2_320x240`

Y variantes `aliexpress_*` equivalentes.

> Tip: usa `test_chart()` para validar rotacion, offset y orden de color (si la F sale azul, prueba perfil/ajuste BGR alterno).

## Uso rapido

```python
from machine import Pin, SPI
from micropython_tft import TFTGraphics

spi = SPI(0, baudrate=40_000_000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(19))
tft = TFTGraphics(spi, cs=Pin(17, Pin.OUT), dc=Pin(20, Pin.OUT), rst=Pin(21, Pin.OUT), profile="adafruit_1_3_240x240")

tft.init_display()
tft.clear_display()
tft.display_on()

tft.fore = tft.colour(255, 0, 0)
tft.move_to(20, 20)
tft.fill_rect(80, 40)

tft.fore = tft.colour(255, 255, 255)
tft.move_to(26, 34)
tft.plot_text("Hola TFT")
```

## API principal

Metodos (snake_case):

- `init_display()`
- `display_on()`
- `clear_display()`
- `move_to(x, y)` / `move_by(dx, dy)`
- `plot_point(x, y)`
- `draw_to(x, y)` / `draw_by(dx, dy)`
- `draw_rect(w, h)` / `fill_rect(w, h)`
- `draw_circle(r)` / `fill_circle(r)`
- `draw_triangle(...)` / `fill_triangle(...)`
- `draw_quad(...)` / `fill_quad(...)`
- `plot_char(c)` / `plot_text(text)` / `plot_int(n)`
- `test_chart()`

Alias compatibles estilo C/Arduino:

- `InitDisplay`, `DisplayOn`, `ClearDisplay`
- `MoveTo`, `MoveBy`, `PlotPoint`
- `DrawTo`, `DrawBy`, `DrawRect`, `FillRect`
- `DrawCircle`, `FillCircle`
- `DrawTriangle`, `DrawTriangleBy`, `FillTriangle`, `FillTriangleBy`
- `DrawQuad`, `DrawQuadBy`, `FillQuad`, `FillQuadBy`
- `PlotChar`, `PlotChars`, `PlotText`, `PlotInt`, `TestChart`

Propiedades globales equivalentes:

- `tft.fore` (foreground, RGB565)
- `tft.back` (background, RGB565)
- `tft.scale` (escala de texto)
- `tft.xpos`, `tft.ypos` (cursor/plot current position)

## Ejemplos de dibujo

### 1) Primitivas basicas

```python
tft.fore = tft.colour(255, 255, 0)
tft.move_to(10, 10)
tft.draw_rect(220, 220)

tft.fore = tft.colour(0, 255, 255)
tft.move_to(20, 20)
tft.draw_to(200, 200)

tft.fore = tft.colour(255, 0, 255)
tft.move_to(120, 120)
tft.fill_circle(30)
```

### 2) Triangulos y quads

```python
tft.fore = tft.colour(255, 64, 64)
tft.move_to(40, 40)
tft.fill_triangle(120, 40, 80, 140)

tft.fore = tft.colour(64, 128, 255)
tft.move_to(30, 170)
tft.fill_quad_by(50, 30, 50, -30, -50, -30)
```

### 3) Texto escalado

```python
tft.back = tft.colour(0, 0, 0)
tft.fore = tft.colour(255, 255, 255)
tft.scale = 1
tft.move_to(8, 8)
tft.plot_text("Temp:")

tft.fore = tft.colour(0, 255, 0)
tft.scale = 2
tft.plot_int(253)
tft.scale = 1
tft.plot_char("~")  # simbolo de grados en la fuente original
```

### 4) Test chart de orientacion

```python
tft.clear_display()
tft.fore = tft.colour(255, 255, 255)
tft.test_chart()
```

### 5) Demo completa tipo Sampler

```python
import urandom
from demos import sampler

sampler(tft, urandom)
```

## Rendimiento y notas

- `fill_rect()` usa escritura por bloques para reducir overhead SPI.
- No usa framebuffer completo (ahorra RAM en MCUs pequenas).
- Se agrego clipping simple en `plot_point` y `fill_rect`.
- `fill_quad` y `fill_triangle` replican la idea del algoritmo original (quads concavos no soportados de forma general).

## Compatibilidad

Probado localmente con smoke test en CPython (`tests_smoke.py`) usando fakes de SPI/Pin.
La validacion final de timings/colores depende del hardware real y del display especifico.

## Prueba local (host)

```bash
python3 main.py
```

## Creditos

Trabajo original: David Johnson-Davies (Technoblogy), licencias MIT en los fuentes originales.

Este repositorio contiene un port para facilitar uso en MicroPython manteniendo filosofia y API del proyecto original.

