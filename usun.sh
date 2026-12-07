#!/bin/bash
# Usuwa apke Deck QR (i stara apke Deck) z telefonu podlaczonego kablem. Jedno polecenie:
#   bash -c "$(curl -fsSL https://raw.githubusercontent.com/KubaCh7/stream_machine_qr/main/usun.sh)"

ok()   { printf '\033[32m✔ %s\033[0m\n' "$1"; }
blad() { printf '\033[31m✘ %s\033[0m\n' "$1"; }
info() { printf '\033[36m• %s\033[0m\n' "$1"; }
uwaga() { printf '\033[33m! %s\033[0m\n' "$1"; }

echo "=== Deck QR: usuwanie apki z telefonu ==="
if ! command -v adb >/dev/null 2>&1; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [ -x "$b" ] && eval "$("$b" shellenv)" && break
  done
fi
if ! command -v adb >/dev/null 2>&1; then
  blad "Nie ma adb. Wklej najpierw polecenie instalacji z gory strony (doinstaluje adb), potem to."
  exit 1
fi

adb start-server >/dev/null 2>&1
telefony() { adb devices 2>/dev/null | awk -v s="$1" 'NR > 1 && $2 == s { print $1 }'; }
GOTOWE="$(telefony device)"
if [ -z "$GOTOWE" ]; then
  uwaga "Podlacz telefon kablem i odblokuj go. W okienku 'Zezwolic na debugowanie USB?' stuknij 'Zezwol'. Czekam do 60 s..."
  for _ in $(seq 1 30); do
    sleep 2
    GOTOWE="$(telefony device)"
    [ -n "$GOTOWE" ] && break
  done
fi
if [ -z "$GOTOWE" ]; then
  blad "Nie widze telefonu. Sprawdz kabel i Opcje programisty > Debugowanie USB. adb widzi:"
  adb devices -l
  exit 1
fi

for NR in $GOTOWE; do
  NAZWA="$(adb -s "$NR" shell getprop ro.product.model 2>/dev/null | tr -d '\r')"
  USUNIETO=0
  for PAKIET in pl.streamdeck.deckqr pl.streamdeck.deck; do
    if adb -s "$NR" shell pm list packages 2>/dev/null | grep -qx "package:$PAKIET"; then
      WYNIK="$(adb -s "$NR" uninstall "$PAKIET" 2>&1)"
      if adb -s "$NR" shell pm list packages 2>/dev/null | grep -qx "package:$PAKIET"; then
        # zwykle usuwanie nie przeszlo: usun dla biezacego uzytkownika
        adb -s "$NR" shell pm uninstall --user 0 "$PAKIET" >/dev/null 2>&1
      fi
      if adb -s "$NR" shell pm list packages 2>/dev/null | grep -qx "package:$PAKIET"; then
        blad "Nie udalo sie usunac $PAKIET z ${NAZWA:-$NR}: $(echo "$WYNIK" | tail -1)"
      else
        ok "Usunieto $PAKIET z telefonu ${NAZWA:-$NR}"
        USUNIETO=1
      fi
    fi
  done
  [ "$USUNIETO" = 0 ] && info "Na telefonie ${NAZWA:-$NR} nie bylo apki Deck QR ani Deck."
done
echo "=== Gotowe ==="
