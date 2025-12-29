/**
 * ESP32 Chess Client
 * 
 * This example shows how to use the Stockfish API from an ESP32
 * 
 * Hardware Requirements:
 * - ESP32 board
 * - WiFi connection
 * 
 * Libraries Required:
 * - WiFi.h (built-in)
 * - HTTPClient.h (built-in)
 * - ArduinoJson (install via Library Manager)
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Stockfish API endpoint - YOUR LIVE API!
const char* apiUrl = "https://chess-stockfish-api.shinojcm-chess.workers.dev";

// Current chess position (FEN notation)
String currentFEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

// Difficulty level (1-20)
int difficultyLevel = 5;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n♟️ ESP32 Chess Client");
  Serial.println("Connecting to WiFi...");
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\n✅ WiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
  
  // Get best move for starting position
  String bestMove = getBestMove(currentFEN, difficultyLevel);
  
  if (bestMove != "") {
    Serial.println("\n🎯 Best move: " + bestMove);
  } else {
    Serial.println("\n❌ Failed to get move");
  }
}

void loop() {
  // Nothing to do in loop for this example
  delay(1000);
}

/**
 * Get best move from Stockfish API
 * 
 * @param fen - Chess position in FEN notation
 * @param level - Difficulty level (1-20)
 * @return Best move in UCI format (e.g., "e2e4") or empty string on error
 */
String getBestMove(String fen, int level) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("❌ WiFi not connected");
    return "";
  }
  
  HTTPClient http;
  
  Serial.println("\n📡 Requesting best move...");
  Serial.println("FEN: " + fen);
  Serial.println("Level: " + String(level));
  
  // Begin HTTP connection
  http.begin(apiUrl);
  http.addHeader("Content-Type", "application/json");
  
  // Create JSON payload
  StaticJsonDocument<512> doc;
  doc["fen"] = fen;
  doc["level"] = level;
  
  String payload;
  serializeJson(doc, payload);
  
  Serial.println("Payload: " + payload);
  
  // Send POST request
  unsigned long startTime = millis();
  int httpCode = http.POST(payload);
  unsigned long elapsed = millis() - startTime;
  
  Serial.println("Response time: " + String(elapsed) + "ms");
  
  String bestMove = "";
  
  if (httpCode == 200) {
    String response = http.getString();
    Serial.println("Response: " + response);
    
    // Parse JSON response
    StaticJsonDocument<512> responseDoc;
    DeserializationError error = deserializeJson(responseDoc, response);
    
    if (error) {
      Serial.println("❌ JSON parsing failed: " + String(error.c_str()));
    } else {
      bestMove = responseDoc["move"].as<String>();
      int depth = responseDoc["depth"];
      
      Serial.println("✅ Success!");
      Serial.println("Move: " + bestMove);
      Serial.println("Depth: " + String(depth));
    }
  } else {
    Serial.println("❌ HTTP error: " + String(httpCode));
    Serial.println(http.getString());
  }
  
  http.end();
  
  return bestMove;
}

/**
 * Example: Update position after a move
 * 
 * In a real chess game, you would:
 * 1. Make the AI's move on your board
 * 2. Make the player's move
 * 3. Convert the new position to FEN
 * 4. Call getBestMove() again
 */
void makeMove(String move) {
  Serial.println("Making move: " + move);
  
  // TODO: Update your chess board
  // TODO: Convert new position to FEN
  // TODO: Store in currentFEN
  
  // For now, just print
  Serial.println("Move applied (implement board logic here)");
}

/**
 * Example: Play a full game
 */
void playGame() {
  // Start from initial position
  currentFEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
  
  for (int moveCount = 0; moveCount < 10; moveCount++) {
    Serial.println("\n--- Move " + String(moveCount + 1) + " ---");
    
    // Get AI move
    String aiMove = getBestMove(currentFEN, difficultyLevel);
    
    if (aiMove == "") {
      Serial.println("Game over or error");
      break;
    }
    
    Serial.println("AI plays: " + aiMove);
    
    // TODO: Apply move to board and update FEN
    // makeMove(aiMove);
    
    // TODO: Get player move or make random move
    // TODO: Update FEN again
    
    delay(2000); // Wait before next move
  }
}
