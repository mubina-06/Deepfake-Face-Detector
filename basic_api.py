#!/usr/bin/env python3
"""
Basic API mock without any external dependencies
Run with: python basic_api.py
"""

import json
import random
import socket
from socketserver import ThreadingMixIn
from http.server import HTTPServer, BaseHTTPRequestHandler

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    allow_reuse_address = True

class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # Suppress default logging
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/health':
            response = {
                "status": "ok",
                "model_loaded": True,
                "version": "basic-mock"
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path.startswith('/predict/'):
            # Generate mock response
            label = random.choice(["REAL", "FAKE"])
            conf = random.uniform(0.3, 0.8)
            
            response = {
                "label": label,
                "confidence": round(conf, 4),
                "real_prob": round((1-conf)*100, 2) if label == "REAL" else round((1-conf)*100, 2),
                "fake_prob": round(conf*100, 2) if label == "FAKE" else round(conf*100, 2),
                "processing_time": round(random.uniform(0.1, 1.5), 3),
                "annotated": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ...", # Mock base64
                "original": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ...",
                "heatmap": None,
                "overlay": None
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    port = 8000
    server = ThreadedHTTPServer(('localhost', port), MockHandler)
    print(f"🚀 Mock API running on http://localhost:{port}")
    print(f"   Health: http://localhost:{port}/health")
    print("   Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
        server.shutdown()

if __name__ == "__main__":
    run_server()