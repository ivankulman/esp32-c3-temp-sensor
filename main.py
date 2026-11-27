import machine
import network
import time
import ubinascii

from bmp180 import BMP180
from umqtt.simple import MQTTClient

from config import (WIFI_SSID, WIFI_PASSWORD, WIFI_TIMEOUT_MS, WIFI_TXPOWER,
                    MQTT_SERVER, MQTT_TOPIC, SLEEP_MS, DEV_MODE,
                    LED_PIN, I2C_SCL_PIN, I2C_SDA_PIN, I2C_FREQ)


# --- Configuration ---
# True: stay awake for the first loop, and loop every SLEEP_MS (for development, Thonny stays connected).
# False: normal battery mode, one reading per wake, then deep sleep.
DEV_MODE = True

# --- Hardware setup ---
led = machine.Pin(LED_PIN, machine.Pin.OUT)
led.off()

i2c = machine.I2C(
    0,
    scl=machine.Pin(I2C_SCL_PIN),
    sda=machine.Pin(I2C_SDA_PIN),
    freq=I2C_FREQ,
)
sensor = BMP180(i2c)

CLIENT_ID = ubinascii.hexlify(machine.unique_id())


# --- Helpers ---
def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        return wlan

    wlan.config(txpower=WIFI_TXPOWER)
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    deadline = time.ticks_add(time.ticks_ms(), WIFI_TIMEOUT_MS)
    while not wlan.isconnected():
        if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
            raise OSError('Wi-Fi connection timed out')
        time.sleep_ms(200)

    print('network config:', wlan.ipconfig('addr4'))
    return wlan


def publish_temperature(temp_str):
    client = MQTTClient(CLIENT_ID, MQTT_SERVER)
    client.connect()
    try:
        client.publish(MQTT_TOPIC, temp_str.encode(), qos=1)
    finally:
        client.disconnect()


# --- One measurement cycle ---
def run_once():
    try:
        temp = '{:.2f}'.format(sensor.temperature)   # read sensor before using Wi-Fi
        wifi_connect()
        publish_temperature(temp)
        print('Published', temp, 'to', MQTT_TOPIC)
    except Exception as e:
        print('Cycle failed:', e)
        

# --- Main ---
if DEV_MODE:
    # Stay awake so Thonny and the REPL stay connected. Ctrl-C stops the loop.
    print('DEV_MODE on: looping every', SLEEP_MS, 'ms, no deep sleep')
    while True:
        run_once()
        time.sleep_ms(SLEEP_MS)
        DEV_MODE = False
        
else:
    # On wake the script runs from the top, so each cycle reads, connects, publishes once.
    run_once()
    led.off()
    network.WLAN(network.STA_IF).active(False)
    machine.deepsleep(SLEEP_MS)