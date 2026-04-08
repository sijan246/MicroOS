import network ,dht
import time ,socket
import ntptime ,struct
import machine
import ssd1306
import framebuf


# --- Configuration ---

UTC_OFFSET = 6  # Your local timezone offset (+6 for Bangladesh)

# --- OLED Setup ---
i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
sensor = dht.DHT11(machine.Pin(14))

def connect_wifi():
    """Connects to the Wi-Fi network."""
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        print('Network connected!')
    else:
        print("Failed to connect to Wi-Fi.")

def sync_time(max_retries=10):
    NTP_QUERY = bytearray(48)
    NTP_QUERY[0] = 0x1B
    
    # Direct IPs to bypass DNS issues:
    # 1. Google (time.google.com)
    # 2. Cloudflare (time.cloudflare.com)
    # 3. NTP Pool (fallback)
    ntp_hosts = ["216.239.35.0", "162.159.200.1", "pool.ntp.org"]
    
    for i in range(1, max_retries + 1):
        # Rotate through the hosts
        host = ntp_hosts[i % len(ntp_hosts)]
        
        oled.fill_rect(0, 15, 128, 10, 0)
        oled.text(f"Try {i}: {host[:10]}...", 0, 15)
        oled.show()
        
        try:
            print(f"NTP attempt {i} using {host}...")
            addr = socket.getaddrinfo(host, 123)[0][-1]
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(8) # Increased timeout to 8 seconds
            
            s.sendto(NTP_QUERY, addr)
            msg = s.recvfrom(48)[0]
            s.close()
            
            val = struct.unpack("!I", msg[40:44])[0]
            # Convert NTP time to MicroPython time
            t = val - 3155673600
            
            tm = time.localtime(t)
            # machine.RTC().datetime format: (Y, M, D, weekday, H, M, S, subsecond)
            # Note: tm[6] is weekday (0-6), RTC expects 1-7
            machine.RTC().datetime((tm[0], tm[1], tm[2], tm[6] + 1, tm[3], tm[4], tm[5], 0))
            
            print("Sync Successful!")
            return True
            
        except Exception as e:
            print(f"Error on {host}: {e}")
            time.sleep(2)
            
    return False

"""def sync_time(max_retries=5 ):
    #Tries to fetch NTP time with multiple retries.
    oled.fill(0)
    oled.text("Syncing Time...", 0, 0)
    oled.show()
    
    for i in range(1, max_retries + 1):
        try:
            print(f"NTP sync attempt {i}...")
            oled.fill_rect(0, 15, 128, 10, 0) # Clear status line
            oled.text(f"Attempt: {i}/{max_retries}", 0, 15)
            oled.show()
            
            ntptime.settime()
            print("Sync Successful!")
            oled.text("Success!", 0, 30)
            oled.show()
            time.sleep(1)
            return True
        except Exception as e:
            print(f"Attempt {i} failed: {e}")
            time.sleep(2) # Wait before retrying
            
    oled.text("Sync Failed!", 0, 30)
    oled.show()
    time.sleep(2)
    return False"""
        
def get_time_and_date():
    """Gets the current time/date and formats them."""
    current_time = time.time() + (UTC_OFFSET * 3600)
    
    # local_time is: (year, month, day, hour, minute, second, weekday, yearday)
    local_time = time.localtime(current_time)
    
    # Format Date: DD:MM:YYYY
    date_str = "{:02d}:{:02d}:{:04d}".format(local_time[2], local_time[1], local_time[0])
    
    # Format Time: HH:MM:SS
    time_str = "{:02d}:{:02d}:{:02d}".format(local_time[3], local_time[4], local_time[5])
    
    return time_str, date_str

def draw_large_text(display, text, x, y, scale=2):
    """Draws text scaled up by a given multiplier."""
    # Standard text is 8 pixels wide per character
    text_width = len(text) * 8
    
    # Create a temporary off-screen buffer
    buffer = bytearray(text_width * 8 // 8)
    fb = framebuf.FrameBuffer(buffer, text_width, 8, framebuf.MONO_VLSB)
    
    # Draw standard text to the hidden buffer
    fb.text(text, 0, 0, 1)
    
    # Scan the buffer and draw scaled rectangles on the actual OLED
    for i in range(text_width):
        for j in range(8):
            if fb.pixel(i, j):
                display.fill_rect(x + i * scale, y + j * scale, scale, scale, 1)

# --- Main Program ---
connect_wifi()
sync_time()


temp = "--"
humi = "--"
last_sensor_read = 0

# Main Clock Loop
while True:
    
    if time.time() - last_sensor_read > 3:
       try:
           sensor.measure()
           temp = str(sensor.temperature())
           humi = str(sensor.humidity())
           last_sensor_read = time.time()
       except OSError:
           print("Failed to read sensor.")

    oled.fill(0) # Clear the display
    
    time_str, date_str = get_time_and_date()
    
    # Draw Date (Standard size, centered at the top)
    oled.text(date_str, 24, 5)
    # Draw a separator line
    oled.hline(0, 16, 128, 1) 
        # 3. Bottom Row: Temperature & Humidity
    oled.hline(0, 43, 128, 1)
    # Using a slightly larger font or just standard text for the climate data
    oled.text(f"Temp: {temp}C", 0, 45)
    oled.text(f"Humi: {humi}%", 0, 53)
    
    # Draw Time (Scaled 2x, positioned lower)
    # 8 characters * 8px wide * 2 scale = 128 pixels wide. 
    # Starting at x=0 makes it perfectly fit edge-to-edge!
    draw_large_text(oled, time_str, 0, 24, scale=2)
    
    oled.show()
    
    time.sleep(1)