# MQTT Temperature Publisher (ESP32-C3 + BMP180)

Reads temperature from a BMP180 sensor and publishes it over MQTT. 
Runs on MicroPython 1.29.0.
Developed using Thonny, so please check your indents and style manually ;)

Using deep sleep to save on enerty and not heat up the temperature sensor if it is mounted closely to the microcontroller itself.

## Setup

**1. Create your config file**

Copy `config.example.py` to `config.py` and fill in your Wi-Fi and MQTT values. 
`config.py` is ignored for privacy reasons.

**2. Install the MQTT library on the board**

In the Thonny Shell or the REPL:

Connect the board to your wi-fi first:
```python
import network
import time

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect('wifi-ssid', 'wifi-password')

while not wlan.isconnected():
    time.sleep(0.5)

print('Connected:', wlan.ipconfig('addr4'))
```


Then install mqtt publisher:
```python
import mip
mip.install('umqtt.simple')
```


## Modes

- `DEV_MODE = True` (default): takes one reading without sleeping, then switches to battery mode for later wakes.
- `DEV_MODE = False`: takes a reading and deep-sleeps every `SLEEP_MS` milliseconds.

## Files

| File | Purpose |
|---|---|
| `main.py` | Measurement cycle, MQTT publish, deep sleep |
| `bmp180.py` | BMP180 sensor driver |
| `config.example.py` | Template for settings |
| `config.py` | Your private settings (git ignored) |