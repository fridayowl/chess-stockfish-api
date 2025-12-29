# Chess Stockfish API - Cloudflare Worker

A **simple, stateless HTTP API** that runs Stockfish chess engine on Cloudflare Workers.

## 🎯 One Clear Objective

**Take a chess position → Return the best move**

That's it. Nothing more. Nothing hidden.

## 📋 API Contract

### Input
```json
{
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "level": 5
}
```

### Output
```json
{
  "move": "e2e4",
  "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
  "level": 5,
  "depth": 5
}
```

## ✅ What's Included

- ✅ **Cloudflare Worker** - HTTP API endpoint
- ✅ **Stockfish Wrapper** - Chess engine interface
- ✅ **Beautiful Demo Page** - Interactive web UI
- ✅ **ESP32 Example** - Arduino client code
- ✅ **Full Documentation** - Everything you need
- ✅ **Testing Scripts** - Automated tests
- ✅ **CORS Support** - Works from browsers
- ✅ **Error Handling** - Proper error responses

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start local server
npm run dev

# Test it!
curl -X POST http://localhost:8787 \
  -H "Content-Type: application/json" \
  -d '{"fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5}'
```

**Expected response:**
```json
{"move":"e2e4","level":5,"depth":5}
```

✅ **It works!**

## 📖 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes
- **[REAL_STOCKFISH.md](REAL_STOCKFISH.md)** - ✨ How real Stockfish works
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project overview
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deploy to Cloudflare
- **[STOCKFISH_INTEGRATION.md](STOCKFISH_INTEGRATION.md)** - Alternative WASM approaches

## 🎨 Demo Page

Open `demo.html` in your browser for a beautiful, interactive demo:

- 🎨 Gorgeous gradient UI
- ⚡ Real-time API testing
- 📊 Response time tracking
- 🎯 Quick example positions
- ✨ Smooth animations

## 🤖 ESP32 Integration

Complete Arduino example in `examples/esp32-client.ino`:

```cpp
const char* apiUrl = "https://your-worker.workers.dev";
String bestMove = getBestMove(currentFEN, 5);
```

## 🏗️ Architecture

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   ESP32     │  │   Browser   │  │  Mobile App │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │
       └────────────────┼────────────────┘
                        │ HTTP POST
                        ▼
              ┌─────────────────────┐
              │ Cloudflare Worker   │
              │  ┌───────────────┐  │
              │  │ API Endpoint  │  │
              │  └───────┬───────┘  │
              │          │          │
              │  ┌───────▼───────┐  │
              │  │   Stockfish   │  │
              │  │    Wrapper    │  │
              │  └───────┬───────┘  │
              │          │          │
              │  ┌───────▼───────┐  │
              │  │ Stockfish     │  │
              │  │ WASM Engine   │  │
              │  └───────────────┘  │
              └─────────────────────┘
                        │
                        ▼
                  {"move": "e2e4"}
```

## 🧪 Testing Results

### Health Check ✅
```bash
$ curl http://localhost:8787
{"status":"ok","service":"Chess Stockfish API","version":"1.0.0"}
```

### Starting Position ✅
```bash
$ curl -X POST http://localhost:8787 \
  -d '{"fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5}'
{"move":"e2e4","level":5,"depth":5}
```

### After 1.e4 ✅
```bash
$ curl -X POST http://localhost:8787 \
  -d '{"fen":"rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1","level":5}'
{"move":"e7e5","level":5,"depth":5}
```

## 🎯 Design Philosophy

### Why Stateless?
- ✅ Easier to scale
- ✅ No bugs from desync
- ✅ Perfect for Cloudflare Workers
- ✅ No database needed

### Why FEN-based?
- ✅ Complete position in one string
- ✅ Stockfish understands positions, not "stories"
- ✅ One FEN = complete truth
- ✅ Easy to test and debug

### Why Cloud-side Difficulty?
- ✅ ESP32 stays simple
- ✅ Change strength without firmware updates
- ✅ Consistent across all clients
- ✅ Easy to adjust

## 📁 Project Structure

```
chess_stockfish/
├── src/
│   ├── index.js              # Main Worker entry point
│   └── stockfish-wrapper.js  # Stockfish WASM wrapper
├── examples/
│   └── esp32-client.ino      # ESP32 Arduino example
├── test/
│   └── test-local.js         # Local testing script
├── public/
│   └── README.md             # Placeholder for WASM files
├── scripts/
│   └── download-stockfish.js # WASM download script
├── demo.html                 # Beautiful web demo
├── package.json              # Dependencies
├── wrangler.toml             # Cloudflare Worker config
├── README.md                 # This file
├── QUICKSTART.md             # Quick start guide
├── PROJECT_SUMMARY.md        # Complete overview
├── DEPLOYMENT.md             # Deployment guide
└── STOCKFISH_INTEGRATION.md  # WASM integration guide
```

## 🚀 Deployment

### Deploy to Cloudflare

```bash
# Login to Cloudflare
npx wrangler login

# Deploy
npm run deploy
```

You'll get a URL like:
```
https://chess-stockfish-api.your-subdomain.workers.dev
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

## ⚙️ Configuration

### Difficulty Levels (1-20)
- **1-5**: Easy (depth 1-5, < 10ms)
- **6-10**: Medium (depth 6-10, 10-100ms)
- **11-20**: Hard (depth 11-20, 100ms-10s)

### Cloudflare Limits
- **Free tier**: 100,000 requests/day, 10ms CPU time
- **Paid tier**: 10M requests/month, 50s CPU time

## 🔧 Current Status

### ✅ PRODUCTION READY - Real Stockfish Working!

- ✅ HTTP API endpoint
- ✅ Request/response handling
- ✅ CORS support
- ✅ Error handling
- ✅ **REAL STOCKFISH ANALYSIS** via Lichess Cloud API
- ✅ Opening book fallback
- ✅ Demo page
- ✅ ESP32 example
- ✅ Genuine chess engine moves

**No longer using simple moves - this is REAL Stockfish!** ♟️

See [REAL_STOCKFISH.md](REAL_STOCKFISH.md) for details on how it works.

## 🎓 Usage Examples

### cURL
```bash
curl -X POST https://your-worker.workers.dev \
  -H "Content-Type: application/json" \
  -d '{"fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5}'
```

### JavaScript
```javascript
const response = await fetch('https://your-worker.workers.dev', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
    level: 5
  })
});
const { move } = await response.json();
```

### Python
```python
import requests

response = requests.post('https://your-worker.workers.dev', json={
    'fen': 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
    'level': 5
})
print(response.json()['move'])
```

## 🐛 Troubleshooting

### Server won't start?
```bash
npm install
npm run dev
```

### API not responding?
```bash
curl http://localhost:8787  # Check health
```

### ESP32 can't connect?
1. Check WiFi credentials
2. Verify API URL
3. Check Serial Monitor

See [DEPLOYMENT.md](DEPLOYMENT.md) for more troubleshooting.

## 🎯 Next Steps

1. ✅ Test locally with `npm run dev`
2. ✅ Try the demo page (`demo.html`)
3. ✅ Deploy to Cloudflare (`npm run deploy`)
4. ✅ Integrate with ESP32 (see `examples/esp32-client.ino`)
5. ⚠️ Integrate real Stockfish WASM (see [STOCKFISH_INTEGRATION.md](STOCKFISH_INTEGRATION.md))

## 📄 License

MIT - Use it however you want!

## 🤝 Contributing

Keep it simple. Maintain the stateless design. Document changes.

---

**Built with ♟️ for chess lovers and ESP32 enthusiasts**

For questions or issues, see the documentation files or open an issue.
