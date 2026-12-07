#!/bin/bash
# Otwiera strone z kodem QR do polaczenia telefonu przez Wi-Fi (deck musi dzialac: start.command).
cd "$(dirname "$0")" || exit 1
PORT=$(python3 -c "import json;print(json.load(open('config.json',encoding='utf-8')).get('port',8080))")
open "http://localhost:${PORT}/qr"
