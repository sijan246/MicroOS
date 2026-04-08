import machine, os, time, ssd1306, gc
import network ,framebuf


machine.freq(240000000)
# --- SETTINGS & FILTERS ---
BRIGHTNESS = 255
DIM_TIME = 30 
HIDDEN = ["boot.py", "main.py", "ssd1306.py", "ST7735.py", "wifi.conf", "System Volume Information"]
current_path = "/"

# --- HW INIT ---
i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
# Simplified button check function
btns = {
    "up": machine.Pin(16, machine.Pin.IN, machine.Pin.PULL_UP),
    "down": machine.Pin(17, machine.Pin.IN, machine.Pin.PULL_UP),
    "left": machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP),
    "right": machine.Pin(2, machine.Pin.IN, machine.Pin.PULL_UP),
    "sel": machine.Pin(15, machine.Pin.IN, machine.Pin.PULL_UP)
}

wifi_on = bytearray(b'\x1c\x00c\x00\x80\x80\x1c\x00\x22\x00\x00\x00\x08\x00')
wifi_icon = framebuf.FrameBuffer(wifi_on, 9, 7, framebuf.MONO_HLSB)
image_arrow_curved_left_up_bits = bytearray(b' p\xf8 0\x10\x08')
image_Bluetooth_Idle_bits = bytearray(b' \xb0h00h\xb0 ')
image_DolphinReadingSuccess_bits = bytearray(b'\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x04\x00\x00\x00\x00\x01\xff\xf0\x04\x02\x00\x00\x00\x0e\x00\x0e\x08\x04\x00\x00\x000\x00\x01\x88\x08\x00\x00\x00\xc0\x00\x00@\x10\x00\x00\x01\x00\x00\x00  \x00\x00\x02\x00\x00\x00\x10@\x00\x00\x04\x00\x00\x00\x08\x00\x00\x00\x08\x00\x00\x00\x04\x01\xc0\x00\x10\x00\x00\x00\x02\x0e\x00\x00\x10\x00\x00\x00\x02\x00\x00\x00 \x00\x00\x00\x01\x00\x00\x00 \x00\xf0\x00\x01\x00\xfe\x00@\x03\x0c\x00\x01\x07\x01\x00@\x04~\x00\x00\x98\x00\x80\x80\x09\xff\x00\x00\xe0\x00@\x80\x09\xcf\x00\x00\x80\x00@\x80\x13\xc7\x80\x03\x00\x0f@\x80\x13\xc7\x80\x0c\x00?\xc0\x80\x13\xff\x800\x00\x7f\x80\x00\x13\xff\x80@\x00\xff\x80\x00Y\xff\x00\x00\x01\xff\x00\x00\xa9\xff\x00\x00\x03\xfe\x00\x01T~\x00\x00\x07\xfc\x00\x00\xab\xfe\x00\x00\x0f\xf8\x00\x01U\x81\x80\x00\x1f\xf0\x00\x00\xaa\x00@\x00?\xe0\x00\x01T\x00\x00\x00\x7f\xc0\x00\x00\xa8\x00\x00\x00\xff\x80\x00\x00P\x00\x00\x03\xff\x00\x00\x00\x00\x00\x00\x0f\x1f\xe0\x00\x00\x00\x08\x00<\x06\xbf\x00\x00\x00\x04\x00\xf8\x01\xd5\xc0\x00\x00\x03\x07\xf8\x00j\xe0\x00\x00\x00\xff\xfc\x00\x15\xe0\x00\x00\x00\x00\x7f\xff\xfe \x00\x00\x00\x00\x00\x00\x00@\x00\x00\x00\x00\x00\x00\x00\x80\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x06\x00\x00\x00\x00\x00\x00\x008\x00\x00\x00\x00\x00\x00\x1f\xc0\x00\x00\x00\x00\x00\x1f\xf0\x00\x00\x00\x00\x00\x03\xff\xf0\x00\x00\x00\x00\x00\x05\xff\xf0\x00\x00\x00\x00\x00\x02\xff\xf0\x00\x00\x00\x00\x00\x01\x7f\xd0\x00\x00\x00\x00\x00\x00\xaa\xa8\x00\x00\x00\x00\x00\x00UX\x00\x00\x00\x00\x00\x00*\xa8\x00\x00\x00\x00\x00\x00\x15T\x00\x00\x00\x00\x00\x00\x0a\x84\x00\x00\x00\x00\x00\x00\x00\x04\x00\x00\x00\x00\x00\x00\x00\x04\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x02\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00')
image_folder_explorer_bits = bytearray(b'<\x00\x00B\x00\x00\x81\xff\x00\x80\x00\x80\xbf\xfe\x80\xc0\x01\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x80\x00\x80\x7f\xff\x00')
image_Layer_14_bits = bytearray(b'\x7f\xff\xfe\x00\x84\x10A\x00\x84\x10A\xc0\x84\x10A@\x84\x10A@\x84\x10A\xc0\x84\x10A\x00\x7f\xff\xfe\x00')
image_Layer_3_bits = bytearray(b'\x1c\x00c\x00\x80\x80\x1c\x00\x22\x00\x00\x00\x08\x00')
image_menu_options_bits = bytearray(b'\x00\x00\xef\xfc\xa8\x04\xef\xfc\x00\x00\x00\x00\xef\xfc\xa8\x04\xef\xfc\x00\x00\x00\x00\xef\xfc\xa8\x04\xef\xfc\x00\x00\x00\x00')
image_network_bits = bytearray(b'\x80')
image_Volup_bits = bytearray(b'\x121\xf5\xf51\x12')

# Mount SD if present
try:
    spi = machine.SPI(1, baudrate=40000000, sck=machine.Pin(18), mosi=machine.Pin(23), miso=machine.Pin(19))
    sd = sdcard.SDCard(spi, machine.Pin(5))
    os.mount(sd, "/sd")
except:
    pass
# --- CORE FUNCTIONS ---
import json

def save_wifi(ssid, password):
    config = {"ssid": ssid, "pass": password}
    try:
        with open("wifi.conf", "w") as f:
            json.dump(config, f)
        return True
    except:
        return False

def load_wifi():
    try:
        with open("wifi.conf", "r") as f:
            return json.load(f)
    except:
        return None

def auto_connect():
    config = load_wifi()
    if config:
        oled.fill(0)
        oled.text("Auto-Connecting", 0, 0)
        oled.text(config['ssid'], 0, 15)
        oled.show()
        
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        wlan.connect(config['ssid'], config['pass'])
        
        # Wait 5 seconds to see if it connects
        for _ in range(5):
            if wlan.isconnected():
                oled.text("Online!", 0, 35)
                oled.show()
                time.sleep(1)
                return True
            time.sleep(1)
    return False

def wifi_connect_app():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    # --- Step 1: Scan (Same as before) ---
    oled.fill(0)
    oled.text("Scanning...", 30, 25)
    oled.show()
    nets = sorted(wlan.scan(), key=lambda x: x[3], reverse=True)
    idx = 0
    selected_ssid = ""
    while True:
        oled.fill(0)
        oled.text("SELECT WIFI", 0, 0)
        oled.hline(0, 10, 128, 1)
        for i in range(min(4, len(nets))):
            curr = (idx // 4 * 4) + i
            if curr < len(nets):
                ssid = nets[curr][0].decode('utf-8')[:15]
                y = 15 + (i * 12)
                if curr == idx: oled.fill_rect(0, y-2, 128, 12, 1)
                oled.text(ssid, 5, y, 0 if curr == idx else 1)
        oled.show()
        if not btns["down"].value(): idx = (idx + 1) % len(nets); time.sleep(0.25)
        if not btns["up"].value(): idx = (idx - 1) % len(nets); time.sleep(0.25)
        if not btns["left"].value(): return
        if not btns["sel"].value():
            selected_ssid = nets[idx][0].decode('utf-8')
            time.sleep(0.3); break

    # --- Step 2: Fixed Keyboard (Compact Layout) ---
    chars = "abcdefghijklmnopqrstuvwxyz0123456789._!@#" # 41 chars
    kb_idx = 0
    password = ""
    
    while True:
        oled.fill(0)
        oled.text(f"SSID:{selected_ssid[:8]}", 0, 0)
        # Show actual password for easier typing, but shorter
        oled.text(f">{password[-14:]}", 0, 11) 
        oled.hline(0, 21, 128, 1)
        
        # Grid Math: 11 columns x 4 rows
        # x_gap = 11 pixels, y_gap = 10 pixels
        for i, char in enumerate(chars):
            col = i % 11
            row = i // 11
            x = 2 + (col * 11)
            y = 24 + (row * 10)
            if i == kb_idx:
                oled.fill_rect(x-1, y-1, 10, 9, 1)
                oled.text(char, x, y, 0)
            else:
                oled.text(char, x, y, 1)
        # Action Buttons at the bottom right
        # We'll use -1 for DEL and -2 for OK
        oled.text("DEL", 95, 0, 1 if kb_idx != -1 else 0)
        if kb_idx == -1: oled.fill_rect(93, -1, 30, 10, 1); oled.text("DEL", 95, 0, 0)
        oled.text("OK", 100, 11, 1 if kb_idx != -2 else 0)
        if kb_idx == -2: oled.fill_rect(98, 10, 25, 10, 1); oled.text("OK", 100, 11, 0)
        oled.show()
        
        # Navigation Logic
        if not btns["right"].value():
            if kb_idx == -1: kb_idx = -2
            elif kb_idx == -2: kb_idx = 0
            else: kb_idx = (kb_idx + 1) if kb_idx < len(chars)-1 else -1
            time.sleep(0.15)
            
        if not btns["left"].value():
            if kb_idx == 0: kb_idx = -2
            elif kb_idx == -2: kb_idx = -1
            else: kb_idx -= 1
            time.sleep(0.15)

        if not btns["down"].value():
            if kb_idx >= 0:
                kb_idx = kb_idx + 11
                if kb_idx >= len(chars): kb_idx = -2 # Jump to OK if we hit bottom
            time.sleep(0.15)

        if not btns["up"].value():
            if kb_idx >= 11: kb_idx -= 11
            elif kb_idx < 11 and kb_idx >= 0: kb_idx = -1 # Jump to DEL
            time.sleep(0.15)

        if not btns["sel"].value():
            if kb_idx == -1: # DEL
                password = password[:-1]
            elif kb_idx == -2: # OK
                break
            else:
                password += chars[kb_idx]
            time.sleep(0.2)
            
    # --- Step 3: Connect (Same as before) ---
    oled.fill(0); oled.text("Connecting...", 20, 25); oled.show()
    wlan.connect(selected_ssid, password)
    
    t = 15
    while t > 0 and not wlan.isconnected():
        time.sleep(1); t -= 1
    oled.fill(0)
    msg = "SUCCESS!" if wlan.isconnected() else "FAILED"
    oled.text(msg, 35, 25)
    oled.show(); time.sleep(2)
    # ... inside wifi_connect_app after Step 3 ...
    if wlan.isconnected():
        save_wifi(selected_ssid, password) # <--- Save it here!
        oled.text("SUCCESS & SAVED", 10, 25)
    else:
        oled.text("FAILED", 40, 25)
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

def get_dir_items(path):
    """Returns a list of (name, is_dir) tuples, filtered."""
    try:
        items = []
        # ilistdir returns (name, type, inode, size)
        # type 0x4000 (16384) is directory, 0x8000 (32768) is file
        for item in os.ilistdir(path):
            name = item[0]
            is_dir = item[1] == 0x4000
            if name not in HIDDEN:
                items.append((name, is_dir))
        return sorted(items, key=lambda x: not x[1]) # Folders first
    except:
        return []

def run_python_script(path):
    """Safely executes a .py file."""
    oled.fill(0)
    oled.text("Launching...", 20, 20)
    oled.show()
    try:
        # We use a clean global dict so the app doesn't mess with OS variables
        # But we pass 'oled' so the app can draw
        exec(open(path).read(), {"oled": oled, "machine": machine, "time": time})
    except Exception as e:
        oled.fill(0)
        oled.text("App Error:", 0, 0)
        oled.text(str(e)[:15], 0, 20)
        oled.show()
        time.sleep(2)
        
# --- THE NAVIGATOR ---
def file_explorer():
    global current_path
    idx = 0
    while True:
        items = get_dir_items(current_path)
        if current_path != "/" and current_path != "/sd":
            items.insert(0, (".. [Back]", True))
            
        oled.fill(0)
        oled.text(f"Dir:{current_path[-12:]}", 0, 0)
        oled.hline(0, 10, 128, 1)
        
        # Display list
        for i in range(min(4, len(items))):
            f_idx = (idx // 4 * 4) + i
            if f_idx < len(items):
                name, is_dir = items[f_idx]
                label = f"/{name}" if is_dir else name
                if f_idx == idx:
                    oled.fill_rect(0, 12+(i*12), 128, 11, 1)
                    oled.text(label[:15], 2, 14+(i*12), 0)
                else:
                    oled.text(label[:15], 2, 14+(i*12), 1)
        oled.show()
        
        # Input Logic
        if not btns["down"].value(): idx = (idx + 1) % len(items); time.sleep(0.15)
        if not btns["up"].value(): idx = (idx - 1) % len(items); time.sleep(0.15)
        if not btns["sel"].value():
            name, is_dir = items[idx]
            time.sleep(0.3)
            
            if name == ".. [Back]":
                # Go up one level
                parts = current_path.strip("/").split("/")
                current_path = "/" + "/".join(parts[:-1])
                if current_path == "": current_path = "/"
                idx = 0
            elif is_dir:
                # Enter folder
                current_path = (current_path.rstrip("/") + "/" + name)
                idx = 0
            else:
                # It's a file
                full_path = current_path.rstrip("/") + "/" + name
                if name.endswith(".py"):
                    run_python_script(full_path)
                elif name.endswith(".wav"):
                    # play_audio(full_path) # Call your audio function here
                    pass
        
        if not btns["left"].value(): break # Exit Explorer

# --- REVISED SETTINGS & ABOUT ---

def screen_about():
    # RAM and Flash Calculation
    total_ram = gc.mem_alloc() + gc.mem_free()
    f_stat = os.statvfs("/")
    f_total = (f_stat[0] * f_stat[2]) / 1024
    f_free = (f_stat[0] * f_stat[3]) / 1024
    
    while btns["right"].value():
        oled.fill(0)
        oled.text("SYSTEM INFO", 20, 0)
        oled.text(f"CPU: {machine.freq()//1000000}MHz", 0, 15)
        oled.text(f"RAM: {gc.mem_free()//1024}K/{total_ram//1024}K", 0, 28)
        oled.text(f"Flash: {int(f_free)}K/{int(f_total)}K", 0, 41)
        oled.text("<Back (SEL)", 0, 55)
        oled.show()
    time.sleep(0.3)

# --- The Settig ---
def screen_settings():
    global BRIGHTNESS, DIM_TIME
    sel = 0
    while True:
        oled.fill(0)
        oled.text("- SETTINGS -", 20, 0)
        oled.text(f"{'>' if sel==0 else ' '} Bri: {BRIGHTNESS}", 0, 20)
        oled.text(f"{'>' if sel==1 else ' '} Dim: {DIM_TIME}s", 0, 35)
        oled.text("Exit", 0, 50, sel==2)
        oled.show()
        
        if not btns["down"].value(): sel = (sel + 1) % 3; time.sleep(0.2)
        if not btns["up"].value(): sel = (sel - 1) % 3; time.sleep(0.2)
        if not btns["right"].value():
            if sel == 0: BRIGHTNESS = min(255, BRIGHTNESS + 25); oled.contrast(BRIGHTNESS)
            if sel == 1: DIM_TIME += 10
            time.sleep(0.1)
        if not btns["left"].value():
            if sel == 0: BRIGHTNESS = max(0, BRIGHTNESS - 25); oled.contrast(BRIGHTNESS)
            if sel == 1: DIM_TIME = max(10, DIM_TIME - 10)
            time.sleep(0.1)
            
        if not btns["sel"].value() and sel == 2: break
    time.sleep(0.3)

def wifi_scanner():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    oled.fill(0)
    oled.text("Scanning...", 30, 25)
    oled.show()
    nets = wlan.scan() # returns (ssid, bssid, channel, RSSI, auth, hidden)
    # Sort by signal strength (RSSI is index 3)
    nets = sorted(nets, key=lambda x: x[3], reverse=True)
    idx = 0
    while True:
        oled.fill(0)
        oled.text("WIFI SCANNER", 15, 0)
        oled.hline(0, 10, 128, 1)
        for i in range(min(4, len(nets))):
            curr = (idx // 4 * 4) + i
            if curr < len(nets):
                ssid = nets[curr][0].decode('utf-8')[:12]
                rssi = nets[curr][3]
                color = 0 if curr == idx else 1
                if curr == idx: oled.fill_rect(0, 12+(i*12), 128, 12, 1)
                oled.text(f"{ssid} {rssi}", 2, 14+(i*12), color)
        
        oled.show()
        if not btns["down"].value(): idx = (idx + 1) % len(nets); time.sleep(0.2)
        if not btns["up"].value(): idx = (idx - 1) % len(nets); time.sleep(0.2)
        if not btns["left"].value(): break
    
# --- MAIN HOME SCREEN ---
home_sel = 0
while True:
    oled.fill(0)
    fb_image_network_bits = framebuf.FrameBuffer(image_network_bits, 1, 1, framebuf.MONO_HLSB)
    oled.blit(fb_image_network_bits, 70, 24)
    
    oled.line(0, 12, 128, 12, 1)
    
    fb_image_Layer_3_bits = framebuf.FrameBuffer(image_Layer_3_bits, 9, 7, framebuf.MONO_HLSB)
    oled.blit(fb_image_Layer_3_bits, 4, 2)
    
    fb_image_arrow_curved_left_up_bits = framebuf.FrameBuffer(image_arrow_curved_left_up_bits, 5, 7, framebuf.MONO_HLSB)
    oled.blit(fb_image_arrow_curved_left_up_bits, 61, 28)
    
    fb_image_DolphinReadingSuccess_bits = framebuf.FrameBuffer(image_DolphinReadingSuccess_bits, 59, 63, framebuf.MONO_HLSB)
    oled.blit(fb_image_DolphinReadingSuccess_bits, 37, 11)
    
    fb_image_menu_options_bits = framebuf.FrameBuffer(image_menu_options_bits, 14, 16, framebuf.MONO_HLSB)
    oled.blit(fb_image_menu_options_bits, 7, 47)
    fb_image_folder_explorer_bits = framebuf.FrameBuffer(image_folder_explorer_bits, 17, 16, framebuf.MONO_HLSB)
    oled.blit(fb_image_folder_explorer_bits, 107, 47 )
    oled.text("__" ,107,60, home_sel != 0)    
    
    fb_image_Volup_bits = framebuf.FrameBuffer(image_Volup_bits, 8, 6, framebuf.MONO_HLSB)
    oled.blit(fb_image_Volup_bits, 18, 2)
    
    fb_image_Bluetooth_Idle_bits = framebuf.FrameBuffer(image_Bluetooth_Idle_bits, 5, 8, framebuf.MONO_HLSB)
    oled.blit(fb_image_Bluetooth_Idle_bits, 30, 1)
    
    fb_image_Layer_14_bits = framebuf.FrameBuffer(image_Layer_14_bits, 26, 8, framebuf.MONO_HLSB)
    oled.blit(fb_image_Layer_14_bits, 100, 2)
    oled.show()
    
    if not btns["left"].value(): home_sel = 0; time.sleep(0.5)
    if not btns["right"].value(): home_sel = 1; time.sleep(0.5)
    if not btns["up"].value():
        try:
            auto_connect()
        except:
            print("failed")
            
    if not btns["sel"].value():
        time.sleep(0.3)
        if home_sel == 0:
            # Simple Menu for Apps/Settings
            m_idx = 0
            m_apps = ["Explorer", "Wifi", "WIFI CONNECT", "Setting", "About", "Exit"]
            while True:
                oled.fill(0)
                for i, a in enumerate(m_apps):
                    if i == m_idx: oled.fill_rect(0, i*11, 128, 11, 1)
                    oled.text(a, 4, 2+(i*11), i != m_idx)
                oled.show()
                if not btns["down"].value(): m_idx = (m_idx + 1) % 6; time.sleep(0.2)
                if not btns["up"].value(): m_idx = (m_idx - 1) % 6; time.sleep(0.2)
                if not btns["sel"].value():
                    time.sleep(0.2)
                    if m_apps[m_idx] == "Wifi": wifi_scanner()
                    if m_apps[m_idx] == "Setting": screen_settings()
                    if m_apps[m_idx] == "Explorer": file_explorer()
                    if m_apps[m_idx] == "About": screen_about()
                    if m_apps[m_idx] == "WIFI CONNECT": wifi_connect_app()
                    if m_apps[m_idx] == "Exit": break
                if not btns["left"].value(): break
        else:
            # Jump straight to music folder on SD
            current_path = "/sd" if "/sd" in os.listdir("/") else "/"
            file_explorer()
