import os
from machine import I2C, Pin, I2S
import ssd1306
import time

# --- Setup OLED ---
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
display = ssd1306.SSD1306_I2C(128, 64, i2c)

# --- Setup Internal DAC (I2S) ---
# GPIO 25 and 26 are the internal DAC pins
audio_out = I2S(0, 
                sck=Pin(18),   # Serial Clock (Dummy for DAC)
                ws=Pin(19),    # Word Select (Dummy for DAC)
                sd=Pin(25),    # Data pin (Routes to internal DAC)
                mode=I2S.TX, 
                bits=16, 
                format=I2S.STEREO, 
                rate=22050,    # Match this to your WAV file rate
                ibuf=10000)

# --- UI Functions ---
def show_msg(line1, line2=""):
    display.fill(0)
    display.text(line1, 0, 10)
    display.text(line2, 0, 30)
    display.show()

def play_wav(filename):
    try:
        with open(filename, 'rb') as f:
            # Skip the 44-byte WAV header
            f.seek(44) 
            
            show_msg("Playing:", filename)
            
            # Create a buffer to read chunks
            buf = bytearray(4096)
            
            while True:
                num_read = f.readinto(buf)
                if num_read == 0:
                    break
                
                # Write to the I2S/DAC buffer
                audio_out.write(buf[:num_read])
                
        show_msg("Finished", filename)
    except Exception as e:
        show_msg("Error:", str(e))

# --- Main Execution ---
show_msg("Ready to Play")
time.sleep(1)

# Ensure you have a file named 'music.wav' uploaded to your ESP32
if 'music.wav' in os.listdir():
    play_wav('music.wav')
else:
    show_msg("File Not Found", "Upload music.wav")