from machine import Pin, SoftI2C
import ssd1306
import dht
import time

# 1. Setup I2C and OLED (128x64)
i2c = SoftI2C(scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

# 2. Setup DHT11 sensor
sensor = dht.DHT11(Pin(14))

oled.text('Siddikur ',20,20)

def draw_bar(y, value, max_val, label):
    """Draws a labeled progress bar at a specific Y coordinate."""
    oled.text(label, 0, y)
    # Background box for the bar
    oled.rect(50, y, 75, 8, 1)
    # Fill the bar based on the value percentage
    fill_width = int((value / max_val) * 73)
    oled.fill_rect(51, y+1, fill_width, 6, 1)

while True:
    try:
        time.sleep(2)
        sensor.measure()
        t = sensor.temperature()
        h = sensor.humidity()

        # --- Graphics Routine ---
        oled.fill(0) # Clear screen
        
        # Header with decorative line
        oled.text("Weather MONITOR", 0, 0)
        oled.hline(0, 10, 128, 1)
        
        # Interactive Progress Bars
        # Temp (range 0-50 for DHT11)
        draw_bar(20, t, 50, "TEMP")
        oled.text("{}C".format(t), 0, 30)
        
        # Humidity (range 20-90 for DHT11)
        draw_bar(45, h, 100, "HUMI")
        oled.text("{}%".format(h), 0, 55)

        # "Live" Blinking Indicator
        oled.fill_rect(120, 0, 4, 4, 1)
        
        oled.show()

    except OSError as e:
        oled.fill(0)
        oled.text("SENSOR ERROR", 15, 25)
        oled.show()