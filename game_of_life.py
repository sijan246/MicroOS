import machine, ssd1306, urandom, time

# Display Setup
i2c = machine.SoftI2C(scl=machine.Pin(22), sda=machine.Pin(21), freq=1000000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

W, H = 32, 16 
CELL_SIZE = 4

def create_grid():
    return [[urandom.randint(0, 1) for _ in range(W)] for _ in range(H)]

def get_neighbors(grid, y, x):
    count = 0
    for i in range(-1, 2):
        for j in range(-1, 2):
            if i == 0 and j == 0: continue
            count += grid[(y + i) % H][(x + j) % W]
    return count

def run_game():
    grid = create_grid()
    # Track the last two states to catch loops (oscillators)
    history_1 = []
    history_2 = []
    generations = 0
    
    while True:
        oled.fill(0)
        new_grid = [[0 for _ in range(W)] for _ in range(H)]
        alive_count = 0
        
        for y in range(H):
            for x in range(W):
                if grid[y][x]:
                    oled.fill_rect(x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE-1, CELL_SIZE-1, 1)
                    alive_count += 1
                
                neighbors = get_neighbors(grid, y, x)
                if grid[y][x] == 1 and (neighbors == 2 or neighbors == 3):
                    new_grid[y][x] = 1
                elif grid[y][x] == 0 and neighbors == 3:
                    new_grid[y][x] = 1
        
        oled.show()
        generations += 1
        
        # --- NEW LOOP DETECTION LOGIC ---
        # Check if current grid matches the previous one (Static) 
        # or the one before that (Oscillator)
        if new_grid == grid or new_grid == history_2 or alive_count == 0:
            oled.fill(0)
            oled.text("LOOP DETECTED", 15, 20)
            oled.text("GENS: " + str(generations), 20, 35)
            oled.show()
            time.sleep(2)
            return 
            
        # Rotate History
        history_2 = [row[:] for row in grid] # Deep copy
        grid = new_grid

# Main Loop
while True:
    run_game()
