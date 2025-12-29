# Stockfish WASM Integration Guide

This guide explains how to integrate real Stockfish WASM into the Cloudflare Worker.

## Current Status

The current implementation uses:
- ✅ Working API structure
- ✅ Proper request/response handling
- ✅ Opening book for common positions
- ⚠️ **Placeholder move generation** (not real Stockfish)

## Why Not Real Stockfish Yet?

Stockfish WASM integration in Cloudflare Workers requires:
1. WASM binary file
2. JavaScript wrapper for UCI protocol
3. Proper memory management
4. Worker-compatible module loading

This is complex and requires careful setup.

## Option 1: Use lila-stockfish-web (Recommended)

This is the version used by lichess.org, optimized for web use.

### Steps:

1. **Clone the repository:**
```bash
git clone https://github.com/lichess-org/lila-stockfish-web.git
cd lila-stockfish-web
```

2. **Build the WASM:**
```bash
npm install
npm run build
```

3. **Copy files to your project:**
```bash
cp dist/stockfish.js ../chess_stockfish/public/
cp dist/stockfish.wasm ../chess_stockfish/public/
```

4. **Update `src/stockfish-wrapper.js`:**

```javascript
// Load WASM module
import stockfishWasm from '../public/stockfish.wasm';

export class StockfishEngine {
  constructor() {
    this.worker = null;
    this.ready = false;
  }

  async init() {
    return new Promise((resolve, reject) => {
      // Create worker from WASM
      this.worker = new Worker('/stockfish.js');
      
      this.worker.onmessage = (e) => {
        if (e.data === 'uciok') {
          this.ready = true;
          resolve();
        }
      };

      this.worker.postMessage('uci');

      setTimeout(() => {
        if (!this.ready) reject(new Error('Init timeout'));
      }, 5000);
    });
  }

  async getBestMove(fen, depth) {
    return new Promise((resolve, reject) => {
      this.worker.onmessage = (e) => {
        if (e.data.startsWith('bestmove')) {
          const move = e.data.split(' ')[1];
          resolve(move);
        }
      };

      this.worker.postMessage('ucinewgame');
      this.worker.postMessage(`position fen ${fen}`);
      this.worker.postMessage(`go depth ${depth}`);

      setTimeout(() => reject(new Error('Timeout')), 30000);
    });
  }

  terminate() {
    this.worker?.terminate();
  }
}
```

## Option 2: Use stockfish.js

Simpler but less optimized.

### Steps:

1. **Download files:**
```bash
curl -o public/stockfish.js https://raw.githubusercontent.com/nmrugg/stockfish.js/master/stockfish.js
curl -o public/stockfish.wasm https://raw.githubusercontent.com/nmrugg/stockfish.js/master/stockfish.wasm
```

2. **Update wrangler.toml:**
```toml
[[assets]]
bucket = "./public"
```

3. **Use similar wrapper as Option 1**

## Option 3: Use stockfish.wasm npm package

### Steps:

1. **Install:**
```bash
npm install stockfish.wasm
```

2. **Import in worker:**
```javascript
import Stockfish from 'stockfish.wasm';

const engine = await Stockfish();
```

3. **Use UCI protocol:**
```javascript
engine.postMessage('uci');
engine.onmessage = (line) => {
  console.log(line);
};
```

## Testing Real Stockfish

Once integrated, test with:

```bash
curl -X POST http://localhost:8787 \
  -H "Content-Type: application/json" \
  -d '{
    "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
    "level": 10
  }'
```

Expected response:
```json
{
  "move": "d2d4",
  "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
  "level": 10,
  "depth": 10
}
```

## Cloudflare Workers Limitations

### CPU Time
- Free: 10ms per request
- Paid: 50ms default, up to 50s with config

For Stockfish:
- Depth 1-5: Usually under 10ms ✅
- Depth 6-10: 10-100ms ⚠️
- Depth 11+: 100ms-10s ❌ (requires paid plan)

### Memory
- 128MB limit
- Stockfish WASM is ~1-2MB
- Should be fine ✅

### WASM Support
- Cloudflare Workers support WASM ✅
- But Web Workers API is limited ⚠️

## Recommended Approach

For production use:

1. **Start with Option 1** (lila-stockfish-web)
   - Most optimized
   - Battle-tested (used by lichess.org)
   - Web-first design

2. **Use depth limits:**
   - Level 1-5: depth 1-5 (fast)
   - Level 6-10: depth 6-8 (medium)
   - Level 11-20: depth 9-12 (slow, paid plan needed)

3. **Add caching:**
   - Cache common positions
   - Use Cloudflare KV for opening book
   - Reduce computation time

4. **Monitor performance:**
   - Track CPU time usage
   - Set appropriate timeouts
   - Handle errors gracefully

## Alternative: Use External Stockfish API

If WASM integration is too complex, use an existing API:

- **Lichess API**: https://lichess.org/api
- **Chess.com API**: https://www.chess.com/news/view/published-data-api
- **Self-hosted Stockfish**: Run on your own server

Then your Cloudflare Worker becomes a simple proxy:

```javascript
export default {
  async fetch(request) {
    const { fen, level } = await request.json();
    
    const response = await fetch('https://lichess.org/api/cloud-eval', {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      params: { fen, multiPv: 1 }
    });
    
    const data = await response.json();
    return Response.json({ move: data.pvs[0].moves.split(' ')[0] });
  }
}
```

## Current Demo Status

The current implementation:
- ✅ Works for testing API structure
- ✅ Returns valid UCI moves for common positions
- ✅ Perfect for ESP32 integration testing
- ⚠️ Uses opening book + random moves (not real analysis)
- ❌ Not suitable for actual chess games

## Next Steps

1. Choose integration option (recommended: Option 1)
2. Follow the steps above
3. Test locally
4. Deploy to Cloudflare
5. Update ESP32 code
6. Play real chess! ♟️
