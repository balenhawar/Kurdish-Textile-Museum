#!/bin/bash
cd "$(dirname "$0")"
IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
echo ""; echo "  Kurdish Textile Museum - server is running"
echo "  On this computer:        http://localhost:8080"
[ -n "$IP" ] && echo "  On phones (same Wi-Fi):  http://$IP:8080"
echo "  Keep this window open. Close it to stop the server."; echo ""
(sleep 1; open "http://localhost:8080") &
python3 -m http.server 8080 --bind 0.0.0.0
