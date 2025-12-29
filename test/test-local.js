/**
 * Local testing script for the Chess Stockfish API
 * 
 * Run with: node test/test-local.js
 */

const testCases = [
  {
    name: 'Starting position',
    fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
    level: 5
  },
  {
    name: 'After 1.e4',
    fen: 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1',
    level: 5
  },
  {
    name: 'Checkmate in 1 (easy)',
    fen: 'r1bqkb1r/pppp1Qpp/2n2n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4',
    level: 3
  }
];

async function testAPI(url = 'http://localhost:8787') {
  console.log('🧪 Testing Chess Stockfish API\n');
  console.log(`📍 URL: ${url}\n`);

  for (const test of testCases) {
    console.log(`\n📋 Test: ${test.name}`);
    console.log(`   FEN: ${test.fen}`);
    console.log(`   Level: ${test.level}`);

    try {
      const startTime = Date.now();
      
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          fen: test.fen,
          level: test.level
        })
      });

      const elapsed = Date.now() - startTime;
      const data = await response.json();

      if (response.ok) {
        console.log(`   ✅ Success (${elapsed}ms)`);
        console.log(`   🎯 Best move: ${data.move}`);
        console.log(`   📊 Depth: ${data.depth}`);
      } else {
        console.log(`   ❌ Error: ${data.error}`);
      }

    } catch (error) {
      console.log(`   ❌ Request failed: ${error.message}`);
    }
  }

  console.log('\n✨ Testing complete!\n');
}

// Run tests
const url = process.argv[2] || 'http://localhost:8787';
testAPI(url).catch(console.error);
