# stream_machine_qr

**Mac: wklej do Terminala (telefon na kablu). Instaluje i aktualizuje wszystko, Twoje ustawienia zostają:**

```
bash -c "$(curl -fsSL https://raw.githubusercontent.com/KubaCh7/stream_machine_qr/main/instaluj.sh)"
```

**Usuń apkę Deck QR z telefonu** (telefon na kablu):

```
bash -c "$(curl -fsSL https://raw.githubusercontent.com/KubaCh7/stream_machine_qr/main/usun.sh)"
```

Stream deck z telefonu z Androidem, **łączony kodem QR przez Wi‑Fi** (kabel nie jest potrzebny, ale dalej działa). Telefon pokazuje przyciski, a komputer wykonuje akcje: muzyka, głośność, mikrofon i deafen w Discordzie, pulpit, otwieranie aplikacji i stron, zamykanie aplikacji. Działa na **Windowsie i macOS**.

To osobna wersja projektu [stream_machine](https://github.com/KubaCh7/stream_machine) (tam deck działa tylko po kablu).

<p align="center">
  <a href="https://github.com/KubaCh7/stream_machine_qr/raw/main/android/DeckQR.apk"><img alt="Pobierz apkę Deck QR na telefon" src="https://img.shields.io/badge/Pobierz-Deck%20QR%20(APK)-3ddc84?style=for-the-badge&logo=android&logoColor=white"></a>
  &nbsp;
  <a href="https://github.com/KubaCh7/stream_machine_qr/archive/refs/heads/main.zip"><img alt="Pobierz apkę na komputer" src="https://img.shields.io/badge/Pobierz-apka%20na%20komputer-0078d4?style=for-the-badge&logo=python&logoColor=white"></a>
</p>

### Instalacja i aktualizacja z Maca: jedno polecenie

Telefon podłącz kablem i wklej do Terminala polecenie z samej góry tej strony (zawsze to samo: przy pierwszej instalacji i przy każdej aktualizacji).

Polecenie samo:
- doinstaluje `adb` (przez [Homebrew](https://brew.sh)), jeśli go brakuje,
- pobierze najnowszą wersję decka do `~/Downloads/stream_machine_qr` i go uruchomi (Twoje przyciski w `config.json` zostają; przy pierwszej instalacji bierze je ze zwykłego [stream_machine](https://github.com/KubaCh7/stream_machine), jeśli go masz, i go wyłącza),
- zainstaluje albo zaktualizuje apkę **Deck QR** na telefonie (aktualizacja zostawia zapamiętany komputer, nie trzeba znowu skanować),
- na końcu napisze ✔ albo ✘ i co zrobić, jeśli coś nie wyszło.

**Przy aktualizacji zostaje wszystko Twoje:** `config.json` (przyciski, opcje, nazwy baterii), `klucz.txt` (połączenie przez QR) i dodane ikony aplikacji i stron. Skrypt wgrywa tylko nowy kod. Na Macu dopisuje też raz do `~/.zprofile` ścieżkę Homebrew, żeby `adb` działało w każdym oknie Terminala.

Potem zeskanuj kod QR aparatem telefonu (to samo Wi‑Fi) i stuknij **Otwórz w aplikacji Deck QR**. Na telefonie włączone musi być debugowanie USB.

### Inne komendy (Mac)

| Co | Komenda |
| --- | --- |
| Pokaż kod QR | `~/Downloads/stream_machine_qr/polacz.command` |
| Włącz deck | `~/Downloads/stream_machine_qr/start.command` |
| Wyłącz deck | `~/Downloads/stream_machine_qr/stop.command` |
| Sprawdź telefon i apkę | `adb devices; adb shell pm list packages \| grep deckqr; tail -20 ~/Downloads/stream_machine_qr/deck.log` |

### Apki Deck QR nie ma na telefonie

Polecenie wyżej samo to sprawdza i pisze, co zrobić. Ręcznie możesz sprawdzić tak:

```
adb devices
adb install -r ~/Downloads/stream_machine_qr/android/DeckQR.apk
adb shell pm list packages | grep deckqr
```

| Co wypisało | Co zrobić |
| --- | --- |
| `command not found: adb` | Zainstaluj: `brew install android-platform-tools`. Gdy brakuje też `brew`: najpierw `eval "$(/opt/homebrew/bin/brew shellenv)"`, a jeśli to nie pomoże, zainstaluj Homebrew ze strony [brew.sh](https://brew.sh). |
| okienko **„Zezwolić na debugowanie USB?”** albo `unauthorized` | Pojawia się przy pierwszym połączeniu z komputerem (też na Samsungu z LineageOS). Zaznacz **Zawsze zezwalaj z tego komputera** i stuknij **Zezwól**. Skrypt czeka na to do 60 s i pokazuje, co widzi `adb`. Gdy mimo zgody zostaje `unauthorized`: **Opcje programisty → Odwołaj autoryzacje debugowania USB**, odłącz i podłącz kabel, zezwól jeszcze raz. Jeśli podłączone są dwa telefony, skrypt instaluje na każdym zatwierdzonym. |
| `INSTALL_FAILED_VERIFICATION_FAILURE` | Zablokował **Play Protect** (LineageOS z usługami Google). W okienku stuknij **Zainstaluj mimo to** albo wyłącz **Ustawienia → System → Opcje programisty → Weryfikuj aplikacje z USB** i wklej polecenie jeszcze raz. |
| `Install canceled by user` | Okienko instalacji na telefonie nie zostało zatwierdzone na czas (na Xiaomi „Zainstalować przez USB?” znika po ok. 10 s). Wklej polecenie jeszcze raz i od razu zatwierdź (skrypt sam próbuje do 3 razy). |
| `INSTALL_FAILED_USER_RESTRICTED` (bez okienka) | Xiaomi: **Opcje programisty → Instaluj przez USB** (MIUI może wymagać konta Mi i karty SIM). Potem polecenie jeszcze raz. |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | Na telefonie jest inna wersja Deck QR: odinstaluj ją (przytrzymaj ikonę → Odinstaluj) i wklej polecenie jeszcze raz. |
| pusta lista pod `adb devices` | Sprawdź kabel i **Ustawienia → System → Opcje programisty → Debugowanie USB** (Opcje programisty włączasz: Ustawienia → Informacje o telefonie → 7× „Numer kompilacji”). |
| `Success` i `package:pl.streamdeck.deckqr` | Apka jest zainstalowana: szukaj **Deck QR** w szufladzie aplikacji (przesuń w górę na ekranie głównym). |

Gdy instalacji nic nie odblokuje (np. FRP), Deck QR działa tak samo w przeglądarce: po zeskanowaniu kodu stuknij **Zostań w przeglądarce**, potem menu ⋮ → **Dodaj do ekranu głównego**.

## Dwie aplikacje

| Aplikacja | Co robi |
| --- | --- |
| **Na komputer** (`server.py`, start: `start.bat` / `start.command`) | wykonuje akcje decka i pokazuje **kod QR** do połączenia telefonu (`polacz.bat` / `polacz.command`) |
| **Na telefon** (`android/DeckQR.apk`, „Deck QR”) | deck na pełnym ekranie; pamięta komputer z kodu QR, a bez Wi‑Fi łączy się po kablu |

## Telefony: połączenie kodem QR działa na

- **Redmi 9C** (MIUI i LineageOS),
- **Samsung z LineageOS**.

Kod skanujesz zwykłym aparatem, bez dodatkowych aplikacji:
- **Redmi 9C z MIUI:** aplikacja **Aparat** (od razu rozpoznaje kod) albo aplikacja **Skaner**,
- **LineageOS (Redmi 9C i Samsung):** aparat **Aperture**, tryb **QR** (przewiń tryby u dołu ekranu).

Apka nie potrzebuje usług Google (działa bez GApps), działa od Androida 5.0 do najnowszych.

## Jak połączyć telefon

1. Komputer: uruchom deck (`start.bat` na Windowsie, `start.command` na Macu). Przy pierwszym starcie sama otworzy się strona z kodem QR. Później otwierasz ją przez `polacz.bat` / `polacz.command` (albo `http://localhost:8080/qr`).
2. Windows za pierwszym razem zapyta o **Zaporę Windows**: zaznacz **Sieci prywatne** i kliknij **Zezwól**. Bez tego telefon nie połączy się przez Wi‑Fi.
3. Telefon: zainstaluj **`DeckQR.apk`** (zielony przycisk wyżej). Przy instalacji z pliku Android poprosi o zgodę na instalowanie z nieznanych źródeł. Albo z komputera: `adb install -r android/DeckQR.apk`.
4. Telefon i komputer w **tej samej sieci Wi‑Fi**. Zeskanuj kod aparatem i otwórz link.
5. Na stronie „Połączono z komputerem” stuknij **Otwórz w aplikacji Deck QR**. Apka zapamięta komputer, więc następnym razem po prostu ją otwierasz.

Bez apki też zadziała: stuknij **Zostań w przeglądarce** i dodaj stronę do ekranu głównego (menu ⋮ → „Dodaj do ekranu głównego”).

**Kabel dalej działa:** gdy Wi‑Fi nie odpowiada, apka sama łączy się przez `localhost:8080` (kabel USB i `adb reverse`, jak w zwykłym stream_machine).

## Bezpieczeństwo

- Kod QR zawiera adres komputera i **tajny klucz**. Telefon bez klucza widzi tylko stronę „Połącz telefon kodem QR” i nie może nic zrobić.
- Klucz jest w pliku `klucz.txt` obok decka (git go pomija). Przycisk **Nowy kod** na stronie z kodem robi nowy klucz, a stare telefony tracą dostęp.
- Strony `/qr` i `/claude` działają tylko na samym komputerze.
- Połączenie w sieci to zwykłe HTTP, więc używaj go w domowej sieci Wi‑Fi, nie w publicznej.
- Tylko kabel, bez Wi‑Fi: w `config.json` ustaw `"wifi": false`.

## Komputer: instalacja

**Windows:** zainstaluj [Pythona](https://www.python.org/downloads/), do kabla też ADB (`winget install Google.PlatformTools`). Uruchom `start.bat`, wyłączasz `stop.bat`. Autostart: skrót do `start.bat` w `shell:startup` (Win+R → `shell:startup`).

**macOS:**
1. W Terminalu: `xcode-select --install` (daje `python3`); do kabla też `brew install android-platform-tools` ([brew.sh](https://brew.sh)).
2. Pliki `.command` pobrane z internetu macOS za pierwszym razem blokuje: w folderze decka raz `xattr -dr com.apple.quarantine .`
3. Uruchom `start.command` (wyłączasz `stop.command`). Jeśli zapora macOS jest włączona, zapyta, czy Python może przyjmować połączenia przychodzące: **Zezwól**.
4. Daj zgody w **Ustawienia systemowe → Prywatność i ochrona**:
   - **Dostępność**: Terminal (skróty klawiszowe),
   - **Automatyzacja**: Terminal → System Events (przycisk „Zakończ”) i Spotify (muzyka).

Na Macu przycisk „Pulpit” (Win+D) robi „Pokaż biurko” przez Mission Control. Widżet „teraz gra”, play, następny, poprzedni, przewijanie i suwak „tylko Spotify” sterują Spotify przez AppleScript. „Zakończ” zamyka aplikacje jak Cmd+Q. Zamiast Brave jest **Safari**: przycisk Brave pokazuje się jako Safari, a strony otwierają się w Safari.

## Ustawienia przycisków

`ustawienia.pyw` (Windows) albo `ustawienia.command` (macOS) otwiera okno ustawień. Widzisz w nim podgląd decka: kliknij przycisk, a z boku otworzy się panel z krótką listą (Nazwa, Co robi, Ikona, Kolor, Grupa, Usuń). Kafelek **„+ Dodaj”** na końcu każdej grupy dodaje przycisk w dwóch krokach: **Co ma robić?** (aplikacja z komputera albo strona) → **Wygląd** (nazwa i ikona podpowiedziane same). Po każdej zmianie pojawia się **Cofnij**. Opcje całego decka (motyw, styl, rzędy aplikacji, błyski, kolejność grup, kolumny) są pod przyciskiem z suwakami. Zmiany od razu trafiają do `config.json`, a telefon sam je wczytuje. Deck działa bez tego okna.

**Wygląd decka („Widżety”):** u góry widżety Muzyka, Skróty (mikrofon, deafen ze stanem w słowach) i Baterie (pierścienie jak w iPhonie), niżej aplikacje i strony jako ikonki. Baterie czyta serwer raz na minutę, tylko gdy telefon jest podłączony: myszki/klawiatury/słuchawki Logitech z działającego G HUB oraz słuchawki SteelSeries Arctis Nova Pro Wireless ze stacji bazowej (Windows).

**„Teraz gra” (opcjonalnie lżej):** widżet muzyki pokazuje utwór, okładkę i suwak do przewijania. Działa od razu przez wbudowany PowerShell (ok. 90 MB RAM, gdy telefon jest podłączony). Z oficjalnymi pakietami PyWinRT od Microsoftu bierze ok. 15 MB:

```
python -m pip install --user winrt-runtime winrt-Windows.Media.Control winrt-Windows.Foundation winrt-Windows.Storage.Streams
```

**Ustawienia na telefonie:** przycisk z suwakami w prawym górnym rogu decka otwiera to samo okno ustawień (adres `/ustawienia`), dopasowane do małego ekranu. Opcja **Rzędy aplikacji na ekranie** mówi, ile rzędów aplikacji widać od razu; resztę widać po przewinięciu decka w dół.

**Z telefonu:** stuknij puste miejsce (albo przytrzymaj własny przycisk) i wybierz zakładkę **Strona** albo **Aplikacja**. W zakładce Aplikacja jest lista programów z komputera: stuknięcie dodaje przycisk z ikoną tej apki. Gdy zajmiesz ostatnie puste miejsce, w grupie pojawia się nowe.

**Stan Claude Code:** przy napisie „Aplikacje” widać pigułkę „Claude pracuje · 2:13” albo „Claude skończył”. „Skończył” znika po stuknięciu albo gdy przejdziesz na komputerze do okna Claude. Gdy Claude prosi o zatwierdzenie, z góry zjeżdża pomarańczowy pasek, a telefon wibruje. Stuknięcie paska go chowa. Pigułka jest na środku nad aplikacjami. Stan wysyłają hooki w `~/.claude/settings.json` (`UserPromptSubmit`, `PostToolUse`, `PostToolUseFailure`, `PermissionRequest`, `Notification`, `PreToolUse` dla `AskUserQuestion|ExitPlanMode`, `Stop`, `StopFailure`, `SessionEnd`). Na każdym komputerze dodajesz je raz: `python3 dodaj_hooki_claude.py` (na Windowsie `python`). Skrypt niczego nie kasuje, a kopię zapisuje jako `settings.json.bak`. Każdy hook działa w tle i wysyła:

```
curl -s -m 2 -X POST "http://127.0.0.1:8080/claude?e=working&t=$(date +%s%3N)" -H "X-Deck-Claude: 1" --data-binary @- >/dev/null 2>&1 || true
```

(`e` = `working`, `permission`, `ask`, `stop`, `idle`, `end` albo `seen`; pole `async` hooka ustawione na `true`).

Przyciski aplikacji w `config.json`: `target` to cel na Windowsie, `target_mac` nazwa aplikacji na Macu (np. `"Visual Studio Code"`). Adresy typu `spotify:`, `discord:`, `steam://` działają na obu systemach.

## Pliki

| Plik | Co to |
| --- | --- |
| `server.py` | serwer decka (Windows i macOS), Wi‑Fi z kluczem i strona z kodem QR (`/qr`) |
| `instaluj.sh` | instalacja i aktualizacja na Macu jednym poleceniem (adb, deck, apka na telefon) |
| `usun.sh` | usuwa apkę Deck QR (i starą Deck) z telefonu jednym poleceniem |
| `qr.py` | generator kodów QR (czysty Python, bez bibliotek) |
| `polacz.bat`, `polacz.command` | otwierają stronę z kodem QR |
| `mac.py` | akcje na macOS (osascript) |
| `apki.py` | lista aplikacji z komputera i ich ikony (okno ustawień) |
| `panel.py` | logika ustawień (okno na komputerze i `/ustawienia` na telefonie) |
| `baterie.py` | baterie bezprzewodowych urządzeń (Logitech przez G HUB, SteelSeries Arctis Nova Pro) |
| `dodaj_hooki_claude.py` | dopisuje hooki Claude Code do `~/.claude/settings.json` (stan Claude na decku) |
| `muzyka.py` | „teraz gra” (Windows: sesja multimediów, macOS: Spotify) i przewijanie |
| `glosnosc_apki.py` | głośność jednej aplikacji (Spotify) na Windowsie |
| `config.json` | przyciski i opcje (`"wifi"`, `"port"`) |
| `web/` | wygląd decka na telefonie |
| `ustawienia.pyw`, `ustawienia.html` | okno ustawień |
| `android/` | apka **Deck QR** (`DeckQR.apk`); budowanie: `powershell -ExecutionPolicy Bypass -File android/build.ps1` (JDK 17 + Android SDK, bez Gradle) |
