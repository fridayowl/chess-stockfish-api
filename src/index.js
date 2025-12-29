/**
 * Cloudflare Worker - Stockfish Chess API
 * 
 * Simple HTTP API that:
 * 1. Receives a chess position (FEN) and difficulty level
 * 2. Runs Stockfish
 * 3. Returns the best move
 * 
 * Completely stateless - each request is independent
 */

import { StockfishEngine } from './stockfish-wrapper.js';

export default {
  async fetch(request, env, ctx) {
    // CORS headers for browser access
    const corsHeaders = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    };

    // Handle CORS preflight
    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: corsHeaders });
    }

    // Health check endpoint
    if (request.method === 'GET') {
      return new Response(
        JSON.stringify({ 
          status: 'ok',
          service: 'Chess Stockfish API',
          version: '1.0.0',
          endpoints: {
            POST: '/ - Get best move for a position'
          },
          example: {
            fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
            level: 5
          }
        }), 
        { 
          status: 200, 
          headers: { ...corsHeaders, 'Content-Type': 'application/json' } 
        }
      );
    }

    // Only accept POST requests for move calculation
    if (request.method !== 'POST') {
      return new Response(
        JSON.stringify({ error: 'Method not allowed. Use POST.' }), 
        { 
          status: 405, 
          headers: { ...corsHeaders, 'Content-Type': 'application/json' } 
        }
      );
    }

    try {
      // Parse request body
      const body = await request.json();
      const { fen, level = 5 } = body;

      // Validate FEN
      if (!fen || typeof fen !== 'string') {
        return new Response(
          JSON.stringify({ error: 'Missing or invalid "fen" parameter' }), 
          { 
            status: 400, 
            headers: { ...corsHeaders, 'Content-Type': 'application/json' } 
          }
        );
      }

      // Validate level (1-20)
      const difficulty = Math.max(1, Math.min(20, parseInt(level) || 5));

      // Calculate search depth based on level
      const depth = difficulty;

      // Initialize Stockfish
      const stockfish = new StockfishEngine();
      
      // Get best move
      const bestMove = await stockfish.getBestMove(fen, depth);

      // Clean up
      stockfish.terminate();

      // Return result
      return new Response(
        JSON.stringify({ 
          move: bestMove,
          fen: fen,
          level: difficulty,
          depth: depth
        }), 
        { 
          status: 200, 
          headers: { ...corsHeaders, 'Content-Type': 'application/json' } 
        }
      );

    } catch (error) {
      console.error('Error processing request:', error);
      
      return new Response(
        JSON.stringify({ 
          error: 'Internal server error', 
          message: error.message 
        }), 
        { 
          status: 500, 
          headers: { ...corsHeaders, 'Content-Type': 'application/json' } 
        }
      );
    }
  }
};
