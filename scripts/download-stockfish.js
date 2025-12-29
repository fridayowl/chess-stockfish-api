/**
 * Download Stockfish WASM files
 * 
 * This script downloads the necessary Stockfish WASM files
 * from the official stockfish.js repository
 */

import https from 'https';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const STOCKFISH_VERSION = '16';
const BASE_URL = 'https://raw.githubusercontent.com/nmrugg/stockfish.js/master/';

const files = [
  {
    url: `${BASE_URL}stockfish.js`,
    dest: path.join(__dirname, '../public/stockfish.js')
  },
  {
    url: `${BASE_URL}stockfish.wasm`,
    dest: path.join(__dirname, '../public/stockfish.wasm')
  }
];

async function downloadFile(url, dest) {
  return new Promise((resolve, reject) => {
    const dir = path.dirname(dest);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }

    const file = fs.createWriteStream(dest);
    
    https.get(url, (response) => {
      if (response.statusCode === 200) {
        response.pipe(file);
        file.on('finish', () => {
          file.close();
          console.log(`✅ Downloaded: ${path.basename(dest)}`);
          resolve();
        });
      } else {
        reject(new Error(`Failed to download: ${response.statusCode}`));
      }
    }).on('error', (err) => {
      fs.unlink(dest, () => {});
      reject(err);
    });
  });
}

async function main() {
  console.log('📥 Downloading Stockfish WASM files...\n');
  
  for (const file of files) {
    try {
      await downloadFile(file.url, file.dest);
    } catch (error) {
      console.error(`❌ Error downloading ${file.url}:`, error.message);
    }
  }
  
  console.log('\n✨ Download complete!');
}

main().catch(console.error);
