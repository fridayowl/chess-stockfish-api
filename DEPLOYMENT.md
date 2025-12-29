# Deployment Guide - Chess Stockfish API

This guide will walk you through deploying your Stockfish API to Cloudflare Workers.

## Prerequisites

1. **Cloudflare Account** (free tier works)
   - Sign up at https://dash.cloudflare.com/sign-up

2. **Node.js** installed (v16 or later)
   - Check: `node --version`

3. **npm** installed
   - Check: `npm --version`

## Step 1: Install Dependencies

```bash
cd chess_stockfish
npm install
```

## Step 2: Login to Cloudflare

```bash
npx wrangler login
```

This will open a browser window to authenticate with Cloudflare.

## Step 3: Test Locally

Before deploying, test the worker locally:

```bash
npm run dev
```

This starts a local server at `http://localhost:8787`

### Test with curl:

```bash
curl -X POST http://localhost:8787 \
  -H "Content-Type: application/json" \
  -d '{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "level": 5
  }'
```

### Test with the demo page:

Open `demo.html` in your browser and make sure the API URL is set to `http://localhost:8787`

## Step 4: Deploy to Cloudflare

```bash
npm run deploy
```

This will:
1. Build your worker
2. Upload it to Cloudflare
3. Give you a URL like: `https://chess-stockfish-api.your-subdomain.workers.dev`

## Step 5: Test Production

```bash
curl -X POST https://chess-stockfish-api.your-subdomain.workers.dev \
  -H "Content-Type: application/json" \
  -d '{
    "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "level": 5
  }'
```

## Step 6: Update ESP32 Code

In your ESP32 code (`examples/esp32-client.ino`), update the API URL:

```cpp
const char* apiUrl = "https://chess-stockfish-api.your-subdomain.workers.dev";
```

## Troubleshooting

### Issue: "Stockfish not found"

The `stockfish` npm package may not work directly in Cloudflare Workers because it's designed for Node.js.

**Solution**: We need to use a WASM-compatible version. Update the implementation to use `stockfish.wasm` or a custom WASM build.

### Issue: "CPU time limit exceeded"

Cloudflare Workers have CPU time limits:
- Free tier: 10ms
- Paid tier: 50ms (can be increased to 50s with configuration)

**Solution**: 
1. Reduce the search depth (lower difficulty levels)
2. Upgrade to Cloudflare Workers Paid plan
3. Use the `limits` configuration in `wrangler.toml`

### Issue: "Module not found"

Make sure you're using ES modules (type: "module" in package.json) and the correct import syntax.

## Custom Domain (Optional)

To use a custom domain:

1. Go to Cloudflare Dashboard
2. Select your worker
3. Click "Triggers" tab
4. Add a custom domain

## Monitoring

View logs and analytics:

```bash
npx wrangler tail
```

Or visit the Cloudflare Dashboard → Workers → Your Worker → Logs

## Costs

- **Free Tier**: 100,000 requests/day
- **Paid Tier**: $5/month for 10 million requests

For a chess game, the free tier is more than enough!

## Next Steps

1. ✅ Deploy the worker
2. ✅ Test with demo.html
3. ✅ Update ESP32 code with production URL
4. ✅ Flash ESP32 firmware
5. ✅ Play chess!

## Important Notes

⚠️ **Stockfish WASM Integration**: The current implementation uses the `stockfish` npm package, which may need to be replaced with a WASM-specific version for Cloudflare Workers. See the "Advanced Setup" section below.

## Advanced Setup: Using Stockfish WASM

For production use, you'll need to use a WASM build of Stockfish. Here's how:

### Option 1: Use stockfish.wasm package

```bash
npm install stockfish.wasm
```

Then update `src/stockfish-wrapper.js` to load the WASM file.

### Option 2: Use official Stockfish WASM

1. Download from https://github.com/nmrugg/stockfish.js
2. Place `stockfish.wasm` and `stockfish.js` in your project
3. Update the wrapper to load these files

### Option 3: Use lila-stockfish-web

This is a web-optimized version used by lichess.org:
https://github.com/lichess-org/lila-stockfish-web

## Support

For issues or questions:
- Check Cloudflare Workers docs: https://developers.cloudflare.com/workers/
- Stockfish documentation: https://stockfishchess.org/
