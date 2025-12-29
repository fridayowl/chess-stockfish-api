# Quick Start Guide

Get your Chess Stockfish API running in 5 minutes!

## 🚀 Super Quick Start

```bash
# 1. Install dependencies
npm install

# 2. Start local server
npm run dev

# 3. Test it!
curl -X POST http://localhost:8787 \
  -H "Content-Type: application/json" \
  -d '{"fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5}'
```

Expected response:
```json
{"move":"e2e4","fen":"rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1","level":5,"depth":5}
```

✅ **It works!**

## 📱 Test with Demo Page

1. Open `demo.html` in your browser
2. Click "Get Best Move"
3. Try the example positions
4. See the magic! ✨

## 🌐 Deploy to Cloudflare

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

## 🤖 Use with ESP32

1. Open `examples/esp32-client.ino`
2. Update these lines:
```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* apiUrl = "https://your-worker.workers.dev";
```
3. Upload to ESP32
4. Open Serial Monitor
5. Watch it play chess! ♟️

## 📖 Need More Help?

- **Full docs**: See `README.md`
- **Deployment**: See `DEPLOYMENT.md`
- **Stockfish WASM**: See `STOCKFISH_INTEGRATION.md`
- **Project overview**: See `PROJECT_SUMMARY.md`

## 🎯 What You Get

- ✅ Working HTTP API
- ✅ Beautiful demo page
- ✅ ESP32 example code
- ✅ Full documentation
- ✅ Ready to deploy

## ⚡ Common Commands

```bash
# Development
npm run dev              # Start local server
npm run deploy           # Deploy to Cloudflare
npm test                 # Run tests

# Testing
curl http://localhost:8787                    # Health check
curl -X POST http://localhost:8787 \          # Get move
  -H "Content-Type: application/json" \
  -d '{"fen":"...","level":5}'

# Wrangler
npx wrangler login       # Login to Cloudflare
npx wrangler tail        # View logs
npx wrangler dev         # Start dev server
```

## 🔧 Troubleshooting

### Server won't start?
```bash
npm install
rm -rf node_modules
npm install
```

### API not responding?
Check if server is running:
```bash
curl http://localhost:8787
```

### ESP32 can't connect?
1. Check WiFi credentials
2. Check API URL
3. Check Serial Monitor for errors

## 🎉 That's It!

You now have a working Chess Stockfish API!

**Next steps:**
1. ✅ Test locally
2. ✅ Deploy to Cloudflare
3. ✅ Integrate with ESP32
4. ✅ Play chess!

For production use, see `STOCKFISH_INTEGRATION.md` to integrate real Stockfish WASM.

Happy coding! ♟️
