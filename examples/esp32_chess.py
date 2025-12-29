"""
ESP32 Chess Game with MicroPython
==================================

A complete chess game for ESP32 using MicroPython with:
- User input for moves
- Move validation
- Stockfish API integration
- Win/loss detection
- Game restart functionality

Hardware Requirements:
- ESP32 board
- WiFi connection

Setup Instructions:
1. Flash MicroPython to your ESP32
2. Update WiFi credentials below
3. Upload this file to your ESP32
4. Run: import esp32_chess; esp32_chess.main()
"""

import network
import urequests
import ujson
import time
import gc

# ============================================================================
# CONFIGURATION
# ============================================================================

WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
API_URL = "https://chess-stockfish-api.shinojcm-chess.workers.dev"
DIFFICULTY_LEVEL = 5  # 1-20

# ============================================================================
# CHESS BOARD REPRESENTATION
# ============================================================================

class ChessBoard:
    """Simple chess board representation with move validation"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset board to starting position"""
        self.board = [
            ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],  # Black back rank
            ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],  # Black pawns
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['.', '.', '.', '.', '.', '.', '.', '.'],
            ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],  # White pawns
            ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R'],  # White back rank
        ]
        self.white_to_move = True
        self.move_count = 0
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_rook_a_moved = False
        self.white_rook_h_moved = False
        self.black_rook_a_moved = False
        self.black_rook_h_moved = False
        self.en_passant_target = None
        self.halfmove_clock = 0
        self.fullmove_number = 1
    
    def display(self):
        """Display the chess board"""
        print("\n  +---+---+---+---+---+---+---+---+")
        for i, row in enumerate(self.board):
            rank = 8 - i
            print(f"{rank} | {' | '.join(row)} |")
            print("  +---+---+---+---+---+---+---+---+")
        print("    a   b   c   d   e   f   g   h\n")
    
    def to_fen(self):
        """Convert board to FEN notation"""
        fen_parts = []
        
        # 1. Piece placement
        for row in self.board:
            empty = 0
            row_str = ""
            for square in row:
                if square == '.':
                    empty += 1
                else:
                    if empty > 0:
                        row_str += str(empty)
                        empty = 0
                    row_str += square
            if empty > 0:
                row_str += str(empty)
            fen_parts.append(row_str)
        
        fen = '/'.join(fen_parts)
        
        # 2. Active color
        fen += ' w' if self.white_to_move else ' b'
        
        # 3. Castling availability
        castling = ''
        if not self.white_king_moved:
            if not self.white_rook_h_moved:
                castling += 'K'
            if not self.white_rook_a_moved:
                castling += 'Q'
        if not self.black_king_moved:
            if not self.black_rook_h_moved:
                castling += 'k'
            if not self.black_rook_a_moved:
                castling += 'q'
        fen += ' ' + (castling if castling else '-')
        
        # 4. En passant target
        fen += ' ' + (self.en_passant_target if self.en_passant_target else '-')
        
        # 5. Halfmove clock
        fen += ' ' + str(self.halfmove_clock)
        
        # 6. Fullmove number
        fen += ' ' + str(self.fullmove_number)
        
        return fen
    
    def parse_move(self, move_str):
        """Parse move string (e.g., 'e2e4') to coordinates"""
        if len(move_str) < 4:
            return None
        
        try:
            from_col = ord(move_str[0]) - ord('a')
            from_row = 8 - int(move_str[1])
            to_col = ord(move_str[2]) - ord('a')
            to_row = 8 - int(move_str[3])
            
            if not (0 <= from_col < 8 and 0 <= from_row < 8 and 
                    0 <= to_col < 8 and 0 <= to_row < 8):
                return None
            
            promotion = move_str[4] if len(move_str) > 4 else None
            
            return (from_row, from_col, to_row, to_col, promotion)
        except:
            return None
    
    def is_valid_move(self, move_str):
        """Basic move validation"""
        coords = self.parse_move(move_str)
        if not coords:
            return False, "Invalid move format (use e2e4)"
        
        from_row, from_col, to_row, to_col, promotion = coords
        piece = self.board[from_row][from_col]
        target = self.board[to_row][to_col]
        
        # Check if there's a piece to move
        if piece == '.':
            return False, "No piece at starting position"
        
        # Check if it's the right color's turn
        if self.white_to_move and piece.islower():
            return False, "It's White's turn"
        if not self.white_to_move and piece.isupper():
            return False, "It's Black's turn"
        
        # Check if capturing own piece
        if target != '.':
            if (piece.isupper() and target.isupper()) or \
               (piece.islower() and target.islower()):
                return False, "Cannot capture your own piece"
        
        # Basic piece movement validation
        piece_type = piece.lower()
        
        if piece_type == 'p':  # Pawn
            direction = -1 if piece.isupper() else 1
            start_row = 6 if piece.isupper() else 1
            
            # Forward move
            if from_col == to_col:
                if to_row == from_row + direction and target == '.':
                    return True, "Valid move"
                # Double move from start
                if from_row == start_row and to_row == from_row + 2 * direction:
                    if target == '.' and self.board[from_row + direction][from_col] == '.':
                        return True, "Valid move"
                return False, "Invalid pawn move"
            # Capture
            elif abs(from_col - to_col) == 1 and to_row == from_row + direction:
                if target != '.':
                    return True, "Valid move"
                return False, "Pawns can only move diagonally when capturing"
        
        elif piece_type == 'n':  # Knight
            if (abs(to_row - from_row), abs(to_col - from_col)) in [(2, 1), (1, 2)]:
                return True, "Valid move"
            return False, "Invalid knight move"
        
        elif piece_type == 'b':  # Bishop
            if abs(to_row - from_row) == abs(to_col - from_col):
                if self._is_path_clear(from_row, from_col, to_row, to_col):
                    return True, "Valid move"
                return False, "Path is blocked"
            return False, "Bishops move diagonally"
        
        elif piece_type == 'r':  # Rook
            if from_row == to_row or from_col == to_col:
                if self._is_path_clear(from_row, from_col, to_row, to_col):
                    return True, "Valid move"
                return False, "Path is blocked"
            return False, "Rooks move horizontally or vertically"
        
        elif piece_type == 'q':  # Queen
            if from_row == to_row or from_col == to_col or \
               abs(to_row - from_row) == abs(to_col - from_col):
                if self._is_path_clear(from_row, from_col, to_row, to_col):
                    return True, "Valid move"
                return False, "Path is blocked"
            return False, "Invalid queen move"
        
        elif piece_type == 'k':  # King
            if abs(to_row - from_row) <= 1 and abs(to_col - from_col) <= 1:
                return True, "Valid move"
            return False, "Kings move one square"
        
        return False, "Unknown piece type"
    
    def _is_path_clear(self, from_row, from_col, to_row, to_col):
        """Check if path between squares is clear"""
        row_dir = 0 if from_row == to_row else (1 if to_row > from_row else -1)
        col_dir = 0 if from_col == to_col else (1 if to_col > from_col else -1)
        
        current_row = from_row + row_dir
        current_col = from_col + col_dir
        
        while current_row != to_row or current_col != to_col:
            if self.board[current_row][current_col] != '.':
                return False
            current_row += row_dir
            current_col += col_dir
        
        return True
    
    def make_move(self, move_str):
        """Make a move on the board"""
        valid, message = self.is_valid_move(move_str)
        if not valid:
            return False, message
        
        coords = self.parse_move(move_str)
        from_row, from_col, to_row, to_col, promotion = coords
        
        piece = self.board[from_row][from_col]
        captured = self.board[to_row][to_col]
        
        # Make the move
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = '.'
        
        # Handle pawn promotion
        if promotion and piece.lower() == 'p':
            if to_row == 0 or to_row == 7:
                self.board[to_row][to_col] = promotion.upper() if piece.isupper() else promotion.lower()
        
        # Update castling rights
        if piece.lower() == 'k':
            if piece.isupper():
                self.white_king_moved = True
            else:
                self.black_king_moved = True
        elif piece.lower() == 'r':
            if piece.isupper():
                if from_col == 0:
                    self.white_rook_a_moved = True
                elif from_col == 7:
                    self.white_rook_h_moved = True
            else:
                if from_col == 0:
                    self.black_rook_a_moved = True
                elif from_col == 7:
                    self.black_rook_h_moved = True
        
        # Update move counters
        if captured != '.' or piece.lower() == 'p':
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1
        
        if not self.white_to_move:
            self.fullmove_number += 1
        
        self.white_to_move = not self.white_to_move
        self.move_count += 1
        
        return True, "Move successful"
    
    def find_king(self, is_white):
        """Find the king's position"""
        king = 'K' if is_white else 'k'
        for row in range(8):
            for col in range(8):
                if self.board[row][col] == king:
                    return (row, col)
        return None
    
    def is_checkmate(self):
        """Simple checkmate detection (checks if king is captured)"""
        white_king = self.find_king(True)
        black_king = self.find_king(False)
        
        if white_king is None:
            return True, "Black wins! White king captured."
        if black_king is None:
            return True, "White wins! Black king captured."
        
        return False, ""
    
    def is_stalemate(self):
        """Check for stalemate (50-move rule)"""
        if self.halfmove_clock >= 100:  # 50 moves = 100 half-moves
            return True, "Draw by 50-move rule"
        return False, ""

# ============================================================================
# NETWORK & API
# ============================================================================

def connect_wifi(ssid, password):
    """Connect to WiFi"""
    print("\n♟️  ESP32 Chess Game")
    print("=" * 40)
    print(f"Connecting to WiFi: {ssid}")
    
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        wlan.connect(ssid, password)
        timeout = 20
        while not wlan.isconnected() and timeout > 0:
            print(".", end="")
            time.sleep(0.5)
            timeout -= 1
        print()
    
    if wlan.isconnected():
        print(f"✅ WiFi connected!")
        print(f"IP address: {wlan.ifconfig()[0]}")
        return True
    else:
        print("❌ WiFi connection failed")
        return False

def get_ai_move(fen, level=5):
    """Get best move from Stockfish API"""
    print(f"\n🤖 AI is thinking (level {level})...")
    
    try:
        headers = {'Content-Type': 'application/json'}
        data = ujson.dumps({'fen': fen, 'level': level})
        
        start_time = time.ticks_ms()
        response = urequests.post(API_URL, headers=headers, data=data)
        elapsed = time.ticks_diff(time.ticks_ms(), start_time)
        
        if response.status_code == 200:
            result = ujson.loads(response.text)
            move = result.get('move', '')
            depth = result.get('depth', 0)
            
            print(f"✅ AI move: {move} (depth: {depth}, {elapsed}ms)")
            response.close()
            gc.collect()
            return move
        else:
            print(f"❌ API error: {response.status_code}")
            print(response.text)
            response.close()
            return None
    except Exception as e:
        print(f"❌ Error getting AI move: {e}")
        return None

# ============================================================================
# GAME LOGIC
# ============================================================================

def get_user_move():
    """Get move input from user"""
    while True:
        print("\n📝 Enter your move (e.g., 'e2e4')")
        print("   Or type 'help' for commands")
        move = input("Your move: ").strip().lower()
        
        if move in ['quit', 'exit', 'q']:
            return 'quit'
        elif move in ['restart', 'reset', 'r']:
            return 'restart'
        elif move in ['help', 'h', '?']:
            print_help()
            continue
        elif move:
            return move
        else:
            print("❌ Please enter a move")

def print_help():
    """Print help information"""
    print("\n" + "=" * 40)
    print("CHESS GAME COMMANDS")
    print("=" * 40)
    print("Move format: e2e4 (from square to square)")
    print("  Examples: e2e4, g1f3, e7e8q (pawn promotion)")
    print("\nCommands:")
    print("  help/h/?    - Show this help")
    print("  restart/r   - Restart the game")
    print("  quit/q      - Quit the game")
    print("\nPiece notation:")
    print("  K/k = King    Q/q = Queen")
    print("  R/r = Rook    B/b = Bishop")
    print("  N/n = Knight  P/p = Pawn")
    print("  Uppercase = White, Lowercase = Black")
    print("=" * 40)

def print_game_status(board):
    """Print current game status"""
    print("\n" + "=" * 40)
    print(f"Move #{board.move_count + 1}")
    print(f"Turn: {'White (YOU)' if board.white_to_move else 'Black (AI)'}")
    print(f"FEN: {board.to_fen()}")
    print("=" * 40)

def play_game(difficulty=DIFFICULTY_LEVEL):
    """Main game loop"""
    board = ChessBoard()
    
    print("\n" + "🎮" * 20)
    print("CHESS GAME STARTED!")
    print("🎮" * 20)
    print(f"\nDifficulty: {difficulty}/20")
    print("You are playing as WHITE (uppercase pieces)")
    print("Type 'help' for commands\n")
    
    while True:
        # Display board
        board.display()
        print_game_status(board)
        
        # Check for game over
        is_mate, mate_msg = board.is_checkmate()
        if is_mate:
            print("\n" + "🏆" * 20)
            print(f"GAME OVER: {mate_msg}")
            print("🏆" * 20)
            break
        
        is_draw, draw_msg = board.is_stalemate()
        if is_draw:
            print("\n" + "🤝" * 20)
            print(f"GAME OVER: {draw_msg}")
            print("🤝" * 20)
            break
        
        # Player's turn (White)
        if board.white_to_move:
            move = get_user_move()
            
            if move == 'quit':
                print("\n👋 Thanks for playing!")
                return False
            elif move == 'restart':
                print("\n🔄 Restarting game...")
                return True
            
            valid, message = board.make_move(move)
            if not valid:
                print(f"❌ Invalid move: {message}")
                continue
            
            print(f"✅ You played: {move}")
        
        # AI's turn (Black)
        else:
            fen = board.to_fen()
            ai_move = get_ai_move(fen, difficulty)
            
            if not ai_move:
                print("❌ AI failed to generate move. Game over.")
                break
            
            valid, message = board.make_move(ai_move)
            if not valid:
                print(f"❌ AI made invalid move: {message}")
                print("This shouldn't happen! Game over.")
                break
            
            print(f"🤖 AI played: {ai_move}")
        
        # Small delay for readability
        time.sleep(0.5)
        gc.collect()
    
    # Ask if player wants to play again
    print("\n" + "=" * 40)
    print("Play again? (y/n)")
    again = input("> ").strip().lower()
    return again in ['y', 'yes', 'restart', 'r']

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point"""
    # Connect to WiFi
    if not connect_wifi(WIFI_SSID, WIFI_PASSWORD):
        print("Cannot start game without WiFi connection")
        return
    
    print("\n✅ Ready to play!")
    time.sleep(1)
    
    # Game loop with restart capability
    while True:
        restart = play_game(DIFFICULTY_LEVEL)
        if not restart:
            break
        print("\n" + "🔄" * 20)
        print("STARTING NEW GAME")
        print("🔄" * 20 + "\n")
        time.sleep(1)
    
    print("\n" + "=" * 40)
    print("Thanks for playing ESP32 Chess!")
    print("=" * 40)

# Auto-run if executed directly
if __name__ == "__main__":
    main()
