import machine, ssd1306, time, framebuf, random

# --- HARDWARE ---
# Make sure SCL and SDA match your wiring
i2c = machine.SoftI2C(scl=machine.Pin(22), sda=machine.Pin(21), freq=1000000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

# CHANGED: Using Pin 15 as requested
btn = machine.Pin(15, machine.Pin.IN, machine.Pin.PULL_UP)

# --- SPRITES (16x16) ---
d1 = bytearray([0x07,0xc0,0x07,0xe0,0x07,0xf0,0x07,0xf0,0x07,0xf0,0x07,0xf0,0x07,0x80,0x07,0xf0,0x07,0xe0,0x07,0xe0,0x47,0xe0,0xe7,0xe0,0xff,0xe0,0x7f,0xc0,0x3e,0x00,0x22,0x00])
d2 = bytearray([0x07,0xc0,0x07,0xe0,0x07,0xf0,0x07,0xf0,0x07,0xf0,0x07,0xf0,0x07,0x80,0x07,0xf0,0x07,0xe0,0x07,0xe0,0x47,0xe0,0xe7,0xe0,0xff,0xe0,0x7f,0xc0,0x1e,0x00,0x02,0x00])
cloud = bytearray([0x00,0x00,0x03,0xc0,0x0f,0xf0,0x1f,0xf8,0x3f,0xfc,0x1f,0xf8,0x00,0x00,0x00,0x00])
cact = bytearray([0x06,0x06,0x06,0x06,0x06,0x66,0x66,0x66,0x7e,0x3e,0x06,0x06,0x06,0x06,0x06,0x06])

fb1 = framebuf.FrameBuffer(d1, 16, 16, framebuf.MONO_HLSB)
fb2 = framebuf.FrameBuffer(d2, 16, 16, framebuf.MONO_HLSB)
fbc = framebuf.FrameBuffer(cloud, 16, 8, framebuf.MONO_HLSB)
fbx = framebuf.FrameBuffer(cact, 8, 16, framebuf.MONO_HLSB)

def play():
    d_y, d_vel = 39.0, 0.0
    gravity = 0.6
    speed = 3.5
    
    c_x, cl_x, cl_y = 128.0, 100.0, 10
    score, tick = 0, 0
    last_tick = time.ticks_ms()
    
    while True:
        now = time.ticks_ms()
        dt = (time.ticks_diff(now, last_tick)) / 25.0
        last_tick = now
        tick += 1

        # Jump Logic
        if not btn.value() and d_y >= 39: 
            d_vel = -6.0
            
        d_y += d_vel * dt
        d_vel += gravity * dt
        if d_y > 39: d_y, d_vel = 39, 0

        # Obstacle Movement
        c_x -= speed * dt
        if c_x < -8: 
            c_x = 128
            score += 1
            speed = min(5.0, 3.5 + (score * 0.1)) # Gradually get faster
            
        cl_x -= 0.5 * dt 
        if cl_x < -20: 
            cl_x = 130
            cl_y = random.randint(5, 20)

        # Collision Detection
        if (c_x < 26 and c_x + 4 > 15) and (d_y > 32): 
            return score # Return score to end the game loop

        # Rendering
        oled.fill(0)
        oled.hline(0, 55, 128, 1) # Ground
        oled.blit(fbc, int(cl_x), cl_y) 
        oled.blit(fbx, int(c_x), 39) 
        
        current_fb = fb1 if (tick // 4) % 2 == 0 else fb2
        oled.blit(current_fb, 15, int(d_y))
        
        oled.text(str(score), 110, 0)
        oled.show()

# --- MAIN SYSTEM LOOP ---
while True:
    oled.fill(0)
    oled.text("DINO RUN", 35, 20)
    oled.text("Press BTN 15", 20, 40)
    oled.show()
    
    # Wait for button press to start
    while btn.value(): 
        time.sleep(0.01)
    
    # Start the game
    final_score = play()
    
    # Game Over Screen
    oled.fill(0)
    oled.text("CRASHED!", 35, 20)
    oled.text("Score: " + str(final_score), 30, 35)
    oled.text("Restart?", 35, 50)
    oled.show()
    
    time.sleep(1.0) # Small delay to prevent accidental restart
    while btn.value(): # Wait for another press to go back to start
        time.sleep(0.01)