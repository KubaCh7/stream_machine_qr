@echo off
rem Otwiera strone z kodem QR do polaczenia telefonu przez Wi-Fi (deck musi dzialac: start.bat).
start "" pythonw -c "import json,os,webbrowser;p=json.load(open(os.path.join(r'%~dp0','config.json'),encoding='utf-8')).get('port',8080);webbrowser.open('http://localhost:%%d/qr'%%p)"
