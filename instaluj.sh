#!/bin/bash
# Deck QR na macOS: instalacja i aktualizacja jednym poleceniem (zawsze tym samym):
#   bash -c "$(curl -fsSL https://raw.githubusercontent.com/KubaCh7/stream_machine_qr/main/instaluj.sh)"
# Robi wszystko: adb (przez Homebrew), nowa wersja decka w ~/Downloads/stream_machine_qr, start decka,
# apka Deck QR na telefonie (kabel USB) i na koncu mowi, czy sie udalo.

REPO="https://github.com/KubaCh7/stream_machine_qr"
DIR="$HOME/Downloads/stream_machine_qr"
STARY="$HOME/Downloads/stream_machine"
ok()   { printf '\033[32m✔ %s\033[0m\n' "$1"; }
blad() { printf '\033[31m✘ %s\033[0m\n' "$1"; }
info() { printf '\033[36m• %s\033[0m\n' "$1"; }

echo "=== Deck QR: instalacja / aktualizacja ==="

# 1. adb (narzedzie Androida do instalowania przez kabel)
if ! command -v brew >/dev/null 2>&1; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [ -x "$b" ] && eval "$("$b" shellenv)" && break
  done
fi
if ! command -v adb >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    info "Instaluje adb (android-platform-tools)..."
    brew install android-platform-tools
  else
    blad "Brak Homebrew. Zainstaluj go ze strony https://brew.sh i wklej to polecenie jeszcze raz."
  fi
fi

# 2. Apka na komputer: pobierz najnowsza wersje
TMP="$(mktemp -d)"
info "Pobieram najnowsza wersje decka..."
if ! curl -fsSL -o "$TMP/deck.zip" "$REPO/archive/refs/heads/main.zip" || ! unzip -q "$TMP/deck.zip" -d "$TMP"; then
  blad "Nie udalo sie pobrac decka z GitHuba. Sprawdz internet i wklej polecenie jeszcze raz."
  exit 1
fi
NOWY="$TMP/stream_machine_qr-main"

# zatrzymaj dzialajace decki (stary i nowy uzywaja tego samego portu)
[ -x "$STARY/stop.command" ] && "$STARY/stop.command" >/dev/null 2>&1
[ -x "$DIR/stop.command" ] && "$DIR/stop.command" >/dev/null 2>&1

mkdir -p "$DIR"
PIERWSZY=0; [ -f "$DIR/klucz.txt" ] || PIERWSZY=1
# config.json (Twoje przyciski) i klucz.txt zostaja; przy pierwszej instalacji przyciski ze starego decka
rsync -a --exclude config.json --exclude klucz.txt "$NOWY/" "$DIR/"
if [ ! -f "$DIR/config.json" ]; then
  cp "$STARY/config.json" "$DIR/" 2>/dev/null || cp "$NOWY/config.json" "$DIR/"
fi
chmod +x "$DIR"/*.command
xattr -dr com.apple.quarantine "$DIR" 2>/dev/null
"$DIR/start.command" >/dev/null
sleep 2
PORT="$(python3 -c "import json;print(json.load(open('$DIR/config.json',encoding='utf-8')).get('port',8080))" 2>/dev/null || echo 8080)"
if curl -fs -o /dev/null "http://localhost:$PORT/qr"; then
  ok "Deck dziala na komputerze (folder: $DIR)"
else
  blad "Deck nie wystartowal. Ostatnie linie z deck.log:"
  tail -15 "$DIR/deck.log" 2>/dev/null
fi

# 3. Apka na telefon (kabel USB)
if command -v adb >/dev/null 2>&1; then
  adb start-server >/dev/null 2>&1
  STAN="$(adb get-state 2>/dev/null)"
  if [ "$STAN" = "device" ]; then
    # MIUI pyta "Zainstalowac przez USB?" i po ok. 10 s samo odrzuca: do 3 prob
    for PROBA in 1 2 3; do
      printf '\033[33m! Odblokuj telefon i trzymaj go w rece: gdy pojawi sie okienko, od razu stuknij "Zainstaluj" (masz ok. 10 s). Proba %s z 3.\033[0m\n' "$PROBA"
      WYNIK="$(adb install -r "$DIR/android/DeckQR.apk" 2>&1)"
      case "$WYNIK" in
        *Success*) break ;;
        *"canceled by user"*|*USER_RESTRICTED*)
          [ "$PROBA" -lt 3 ] && { info "Nie zatwierdzone na telefonie. Probuje jeszcze raz za 3 s..."; sleep 3; } ;;
        *) break ;;
      esac
    done
    if adb shell pm list packages 2>/dev/null | grep -q "pl.streamdeck.deckqr"; then
      ok "Apka Deck QR jest na telefonie (szukaj jej w szufladzie aplikacji)"
    else
      blad "Nie udalo sie zainstalowac apki na telefonie:"
      echo "$WYNIK" | tail -3
      case "$WYNIK" in
        *"canceled by user"*) info "Okienko na telefonie nie zostalo zatwierdzone na czas. Wklej polecenie jeszcze raz i od razu stuknij 'Zainstaluj'." ;;
        *USER_RESTRICTED*) info "Na telefonie: Ustawienia > Ustawienia dodatkowe > Opcje programisty > wlacz 'Instaluj przez USB', potem wklej polecenie jeszcze raz." ;;
        *) info "Deck dziala tez w przegladarce: po zeskanowaniu kodu stuknij 'Zostan w przegladarce'." ;;
      esac
    fi
  else
    blad "Nie widze telefonu (stan: ${STAN:-brak}). Podlacz kabel, na telefonie stuknij 'Zezwol' na debugowanie USB i wklej polecenie jeszcze raz."
    adb devices
  fi
else
  blad "Bez adb nie zainstaluje apki na telefonie (patrz wyzej)."
fi

# 4. Kod QR do zeskanowania (przy pierwszym starcie deck otwiera go sam)
[ "$PIERWSZY" = 1 ] || open "http://localhost:$PORT/qr"
rm -rf "$TMP"
echo "=== Gotowe. Zeskanuj kod QR aparatem telefonu (to samo Wi-Fi) i stuknij 'Otworz w aplikacji Deck QR'. ==="
