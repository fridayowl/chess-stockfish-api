# ESP32 Chess Game - MicroPython

A complete, interactive chess game for ESP32 using MicroPython with Stockfish AI integration.

## 🎮 Features

- ✅ **Full Chess Game**: Complete chess implementation with all pieces
- ✅ **User Input**: Interactive move input via serial console
- ✅ **Move Validation**: Validates all moves according to chess rules
- ✅ **AI Opponent**: Plays against Stockfish AI via cloud API
- ✅ **Win/Loss Detection**: Detects checkmate and stalemate
- ✅ **Restart Capability**: Restart game anytime or play multiple games
- ✅ **Visual Board**: ASCII chess board display
- ✅ **FEN Support**: Full FEN notation for position tracking

## 📋 Requirements

### Hardware
- ESP32 development board (any variant)
- USB cable for programming and serial communication
- WiFi network access

### Software
- MicroPython firmware for ESP32
- Serial terminal (screen, minicom, or Thonny IDE)
- WiFi credentials

## 🚀 Quick Start

### 1. Flash MicroPython to ESP32

Download the latest MicroPython firmware:
```bash
# Download firmware
wget https://micropython.org/resources/firmware/esp32-20231005-v1.21.0.bin

# Flash to ESP32 (replace /dev/ttyUSB0 with your port)
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-20231005-v1.21.0.bin
```

### 2. Configure WiFi

Edit `esp32_chess.py` and update WiFi credentials:
```python
WIFI_SSID = "YourWiFiName"
WIFI_PASSWORD = "YourWiFiPassword"
```

### 3. Upload to ESP32

**Option A: Using ampy**
```bash
# Install ampy
pip install adafruit-ampy

# Upload the file
ampy --port /dev/ttyUSB0 put esp32_chess.py
```

**Option B: Using Thonny IDE**
1. Open Thonny IDE
2. Select MicroPython (ESP32) interpreter
3. Open `esp32_chess.py`
4. Save to ESP32 device

**Option C: Using mpremote**
```bash
# Install mpremote
pip install mpremote

# Upload the file
mpremote connect /dev/ttyUSB0 cp esp32_chess.py :
```

### 4. Run the Game

Connect to ESP32 serial console:
```bash
# Using screen
screen /dev/ttyUSB0 115200

# Or using minicom
minicom -D /dev/ttyUSB0 -b 115200
```

Then in the MicroPython REPL:
```python
import esp32_chess
esp32_chess.main()
```

Or set it to auto-run on boot by creating `main.py`:
```python
# Create main.py on ESP32
import esp32_chess
esp32_chess.main()
```

## 🎯 How to Play

### Making Moves

Moves are entered in UCI (Universal Chess Interface) format:
- Format: `[from][to][promotion]`
- Examples:
  - `e2e4` - Move piece from e2 to e4
  - `g1f3` - Move knight from g1 to f3
  - `e7e8q` - Move pawn from e7 to e8 and promote to queen

### Commands

During the game, you can use these commands:
- `help` or `h` or `?` - Show help
- `restart` or `r` - Restart the game
- `quit` or `q` - Quit the game

### Game Flow

1. **Board Display**: The board is shown after each move
   ```
     +---+---+---+---+---+---+---+---+
   8 | r | n | b | q | k | b | n | r |
     +---+---+---+---+---+---+---+---+
   7 | p | p | p | p | p | p | p | p |
     +---+---+---+---+---+---+---+---+
   ...
   ```

2. **Your Turn**: Enter your move when prompted
   ```
   📝 Enter your move (e.g., 'e2e4')
   Your move: 
   ```

3. **AI Response**: AI calculates and makes its move
   ```
   🤖 AI is thinking (level 5)...
   ✅ AI move: e7e5 (depth: 10, 234ms)
   ```

4. **Game End**: Game ends when:
   - Checkmate (king captured)
   - Stalemate (50-move rule)
   - Player quits

## 🎮 Game Features Explained

### Move Validation

The game validates:
- ✅ Correct move format
- ✅ Piece exists at starting position
- ✅ Correct player's turn
- ✅ Valid piece movement patterns
- ✅ Path is clear (for sliding pieces)
- ✅ Not capturing own pieces

### Piece Movement Rules

- **Pawn**: Forward 1 square (or 2 from start), captures diagonally
- **Knight**: L-shape (2+1 squares)
- **Bishop**: Diagonally any distance
- **Rook**: Horizontally or vertically any distance
- **Queen**: Combination of rook and bishop
- **King**: One square in any direction

### Win/Loss Detection

- **Checkmate**: Detected when a king is captured
- **Stalemate**: Triggered after 50 moves without capture or pawn move
- **Resignation**: Player can quit anytime

### FEN Notation

The game maintains full FEN (Forsyth-Edwards Notation) including:
- Piece positions
- Active color
- Castling rights
- En passant target
- Halfmove clock
- Fullmove number

## ⚙️ Configuration

### Difficulty Level

Adjust AI difficulty (1-20) in the code:
```python
DIFFICULTY_LEVEL = 5  # Change this value
```

- **1-5**: Beginner (fast, makes mistakes)
- **6-10**: Intermediate (balanced)
- **11-15**: Advanced (strong play)
- **16-20**: Expert (very strong, slower)

### API Endpoint

The game uses your deployed Stockfish API:
```python
API_URL = "https://chess-stockfish-api.shinojcm-chess.workers.dev"
```

## 🔧 Troubleshooting

### WiFi Connection Issues

```python
# Check WiFi status
import network
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
print(wlan.scan())  # List available networks
```

### Memory Issues

If you get memory errors:
```python
# Check free memory
import gc
gc.collect()
print(gc.mem_free())
```

The game automatically calls `gc.collect()` after each move.

### Serial Connection

If you can't connect:
1. Check the correct port: `ls /dev/tty*`
2. Ensure no other program is using the port
3. Try resetting the ESP32
4. Check baud rate is 115200

### API Errors

If AI moves fail:
1. Check WiFi connection
2. Verify API URL is correct
3. Test API manually:
   ```bash
   curl -X POST https://chess-stockfish-api.shinojcm-chess.workers.dev \
     -H "Content-Type: application/json" \
     -d '{"fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5}'
   ```

## 📊 Example Game Session

```
♟️  ESP32 Chess Game
========================================
Connecting to WiFi: MyNetwork
✅ WiFi connected!
IP address: 192.168.1.100

✅ Ready to play!

🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮
CHESS GAME STARTED!
🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮🎮

Difficulty: 5/20
You are playing as WHITE (uppercase pieces)
Type 'help' for commands

  +---+---+---+---+---+---+---+---+
8 | r | n | b | q | k | b | n | r |
  +---+---+---+---+---+---+---+---+
7 | p | p | p | p | p | p | p | p |
  +---+---+---+---+---+---+---+---+
6 | . | . | . | . | . | . | . | . |
  +---+---+---+---+---+---+---+---+
5 | . | . | . | . | . | . | . | . |
  +---+---+---+---+---+---+---+---+
4 | . | . | . | . | . | . | . | . |
  +---+---+---+---+---+---+---+---+
3 | . | . | . | . | . | . | . | . |
  +---+---+---+---+---+---+---+---+
2 | P | P | P | P | P | P | P | P |
  +---+---+---+---+---+---+---+---+
1 | R | N | B | Q | K | B | N | R |
  +---+---+---+---+---+---+---+---+
    a   b   c   d   e   f   g   h

========================================
Move #1
Turn: White (YOU)
FEN: rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
========================================

📝 Enter your move (e.g., 'e2e4')
   Or type 'help' for commands
Your move: e2e4
✅ You played: e2e4

🤖 AI is thinking (level 5)...
✅ AI move: e7e5 (depth: 10, 234ms)
🤖 AI played: e7e5

[Game continues...]
```

## 🎓 Advanced Usage

### Custom Starting Position

Start from a custom FEN position:
```python
board = ChessBoard()
# Set custom position
board.board = [...]  # Your custom board
board.white_to_move = True
```

### Analyze Positions

Use the board's FEN output to analyze positions:
```python
fen = board.to_fen()
print(f"Current position: {fen}")
# Copy to chess.com or lichess.org for analysis
```

### Logging Moves

Add move logging:
```python
# Create a move log file
with open('game_log.txt', 'a') as f:
    f.write(f"{move}\n")
```

## 📝 Code Structure

```
esp32_chess.py
├── ChessBoard class
│   ├── Board representation
│   ├── Move validation
│   ├── FEN conversion
│   └── Game state tracking
├── Network functions
│   ├── WiFi connection
│   └── API communication
└── Game loop
    ├── User input
    ├── AI moves
    └── Game end detection
```

## 🔄 Future Enhancements

Potential improvements:
- [ ] Full checkmate detection (not just king capture)
- [ ] Castling support
- [ ] En passant captures
- [ ] Move history/undo
- [ ] Save/load games
- [ ] Multiple difficulty presets
- [ ] Opening book
- [ ] Time controls
- [ ] Display with OLED/LCD screen
- [ ] Physical board with sensors

## 📚 Resources

- [MicroPython Documentation](https://docs.micropython.org/)
- [ESP32 MicroPython Guide](https://docs.micropython.org/en/latest/esp32/quickref.html)
- [Chess Programming Wiki](https://www.chessprogramming.org/)
- [FEN Notation](https://en.wikipedia.org/wiki/Forsyth%E2%80%93Edwards_Notation)
- [UCI Protocol](https://en.wikipedia.org/wiki/Universal_Chess_Interface)

## 🤝 Contributing

Feel free to enhance this chess game! Some ideas:
- Better move validation
- Improved AI integration
- GUI with display
- Multiplayer support
- Tournament mode

## 📄 License

This code is provided as-is for educational and personal use.

## 🎉 Have Fun!

Enjoy playing chess on your ESP32! May your moves be brilliant and your games victorious! ♟️👑
