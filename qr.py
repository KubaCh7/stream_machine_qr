"""
Kod QR bez dodatkowych bibliotek (tryb bajtowy, poziom korekcji M, wersje 1-10 = do 216 bajtow).
Algorytm wedlug normy ISO/IEC 18004 (ten sam uklad co popularne generatory, np. Project Nayuki).

    svg = qr.svg("http://192.168.1.5:8080/polacz?k=...")
"""

# Poziom M: slowa korekcji na blok i liczba blokow dla wersji 1..10 (indeks 0 nieuzywany)
ECC_NA_BLOK = (None, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26)
BLOKI = (None, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5)
FORMAT_M = 0  # bity poziomu M w informacji o formacie (L=1, M=0, Q=3, H=2)


def _modulow_danych(ver):
    """Liczba modulow na dane i korekcje (bez wzorow stalych)."""
    r = (16 * ver + 128) * ver + 64
    if ver >= 2:
        n = ver // 7 + 2
        r -= (25 * n - 10) * n - 55
        if ver >= 7:
            r -= 36
    return r


def _slow_danych(ver):
    return _modulow_danych(ver) // 8 - ECC_NA_BLOK[ver] * BLOKI[ver]


# ---------- Reed-Solomon w GF(256), wielomian 0x11D ----------
def _mnoz(x, y):
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z & 0xFF


def _dzielnik(stopien):
    wynik = [0] * (stopien - 1) + [1]
    korzen = 1
    for _ in range(stopien):
        for j in range(stopien):
            wynik[j] = _mnoz(wynik[j], korzen)
            if j + 1 < stopien:
                wynik[j] ^= wynik[j + 1]
        korzen = _mnoz(korzen, 0x02)
    return wynik


def _reszta(dane, dzielnik):
    wynik = [0] * len(dzielnik)
    for b in dane:
        czynnik = b ^ wynik.pop(0)
        wynik.append(0)
        for i, c in enumerate(dzielnik):
            wynik[i] ^= _mnoz(c, czynnik)
    return wynik


# ---------- Uklad modulow ----------
def _pozycje_wyrownania(ver):
    if ver == 1:
        return []
    n = ver // 7 + 2
    krok = (ver * 8 + n * 3 + 5) // (n * 4 - 4) * 2
    return [6] + sorted(ver * 4 + 17 - 7 - i * krok for i in range(n - 1))


class _Kod:
    def __init__(self, ver, slowa):
        self.ver = ver
        self.n = ver * 4 + 17
        self.m = [[False] * self.n for _ in range(self.n)]
        self.staly = [[False] * self.n for _ in range(self.n)]
        self._wzory_stale()
        self._rysuj_slowa(slowa)
        najlepsza, kara_min = 0, None
        for maska in range(8):
            self._maska(maska)
            self._format(maska)
            k = self._kara()
            if kara_min is None or k < kara_min:
                najlepsza, kara_min = maska, k
            self._maska(maska)  # XOR jeszcze raz = cofniecie
        self._maska(najlepsza)
        self._format(najlepsza)

    def _ustaw(self, x, y, czarny):
        self.m[y][x] = czarny
        self.staly[y][x] = True

    def _wzory_stale(self):
        n = self.n
        for i in range(n):          # linie synchronizacji
            self._ustaw(6, i, i % 2 == 0)
            self._ustaw(i, 6, i % 2 == 0)
        for (x, y) in ((3, 3), (n - 4, 3), (3, n - 4)):   # znaczniki w rogach (+ separator)
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < n and 0 <= yy < n:
                        d = max(abs(dx), abs(dy))
                        self._ustaw(xx, yy, d not in (2, 4))
        poz = _pozycje_wyrownania(self.ver)
        for i, a in enumerate(poz):
            for j, b in enumerate(poz):
                if (i == 0 and j == 0) or (i == 0 and j == len(poz) - 1) or (i == len(poz) - 1 and j == 0):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self._ustaw(a + dx, b + dy, max(abs(dx), abs(dy)) != 1)
        self._format(0)              # rezerwacja miejsca (wartosc nadpisana pozniej)
        self._wersja()

    def _format(self, maska):
        dane = FORMAT_M << 3 | maska
        r = dane
        for _ in range(10):
            r = (r << 1) ^ ((r >> 9) * 0x537)
        bity = (dane << 10 | r) ^ 0x5412
        bit = lambda i: (bity >> i) & 1 != 0
        n = self.n
        for i in range(0, 6):
            self._ustaw(8, i, bit(i))
        self._ustaw(8, 7, bit(6))
        self._ustaw(8, 8, bit(7))
        self._ustaw(7, 8, bit(8))
        for i in range(9, 15):
            self._ustaw(14 - i, 8, bit(i))
        for i in range(0, 8):
            self._ustaw(n - 1 - i, 8, bit(i))
        for i in range(8, 15):
            self._ustaw(8, n - 15 + i, bit(i))
        self._ustaw(8, n - 8, True)  # zawsze czarny modul

    def _wersja(self):
        if self.ver < 7:
            return
        r = self.ver
        for _ in range(12):
            r = (r << 1) ^ ((r >> 11) * 0x1F25)
        bity = self.ver << 12 | r
        for i in range(18):
            b = (bity >> i) & 1 != 0
            a, c = self.n - 11 + i % 3, i // 3
            self._ustaw(a, c, b)
            self._ustaw(c, a, b)

    def _rysuj_slowa(self, slowa):
        n, i = self.n, 0
        bity = len(slowa) * 8
        prawa = n - 1
        while prawa >= 1:
            if prawa == 6:
                prawa = 5
            for v in range(n):
                for j in range(2):
                    x = prawa - j
                    w_gore = ((prawa + 1) & 2) == 0
                    y = n - 1 - v if w_gore else v
                    if not self.staly[y][x] and i < bity:
                        self.m[y][x] = (slowa[i >> 3] >> (7 - (i & 7))) & 1 != 0
                        i += 1
            prawa -= 2

    def _maska(self, maska):
        f = (lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
             lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
             lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
             lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0)[maska]
        for y in range(self.n):
            for x in range(self.n):
                if not self.staly[y][x] and f(x, y):
                    self.m[y][x] = not self.m[y][x]

    def _kara(self):
        n, m, wynik = self.n, self.m, 0
        linie = [m[y] for y in range(n)] + [[m[y][x] for y in range(n)] for x in range(n)]
        for linia in linie:
            # serie 5+ tego samego koloru
            dl, kol = 0, None
            for c in linia:
                if c == kol:
                    dl += 1
                else:
                    if dl >= 5:
                        wynik += dl - 2
                    kol, dl = c, 1
            if dl >= 5:
                wynik += dl - 2
            # wzor podobny do znacznika: 1011101 z 4 bialymi po jednej stronie
            s = "".join("1" if c else "0" for c in linia)
            wynik += 40 * (s.count("10111010000") + s.count("00001011101"))
        for y in range(n - 1):       # bloki 2x2
            for x in range(n - 1):
                c = m[y][x]
                if c == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    wynik += 3
        czarne = sum(sum(r) for r in m)
        k = (abs(czarne * 20 - n * n * 10) + n * n - 1) // (n * n) - 1
        wynik += k * 10
        return wynik


def zakoduj(tekst):
    """Zwraca macierz modulow (lista wierszy True/False)."""
    dane = tekst.encode("utf-8")
    for ver in range(1, 11):
        pojemnosc = _slow_danych(ver) * 8
        dl_bitow = 4 + (8 if ver <= 9 else 16) + len(dane) * 8
        if dl_bitow <= pojemnosc:
            break
    else:
        raise ValueError("Za dlugi tekst do kodu QR (najwyzej ok. 200 znakow)")
    bity = []
    def dopisz(wartosc, ile):
        bity.extend((wartosc >> i) & 1 for i in reversed(range(ile)))
    dopisz(0b0100, 4)                                    # tryb bajtowy
    dopisz(len(dane), 8 if ver <= 9 else 16)
    for b in dane:
        dopisz(b, 8)
    dopisz(0, min(4, pojemnosc - len(bity)))             # terminator
    dopisz(0, (8 - len(bity) % 8) % 8)
    wypelnienie = 0xEC
    while len(bity) < pojemnosc:
        dopisz(wypelnienie, 8)
        wypelnienie ^= 0xEC ^ 0x11
    slowa = [int("".join(map(str, bity[i:i + 8])), 2) for i in range(0, len(bity), 8)]

    # podzial na bloki + korekcja, potem przeplot
    ile_blokow, ecc = BLOKI[ver], ECC_NA_BLOK[ver]
    wszystkie = _modulow_danych(ver) // 8
    krotkie = ile_blokow - wszystkie % ile_blokow
    dl_krotkiego = wszystkie // ile_blokow
    dzielnik = _dzielnik(ecc)
    bloki, k = [], 0
    for i in range(ile_blokow):
        dl = dl_krotkiego - ecc + (0 if i < krotkie else 1)
        d = slowa[k:k + dl]
        k += dl
        r = _reszta(d, dzielnik)
        if i < krotkie:
            d = d + [None]
        bloki.append(d + r)
    wynik = []
    for i in range(len(bloki[0])):
        for j, b in enumerate(bloki):
            if b[i] is not None:
                wynik.append(b[i])
    return _Kod(ver, wynik).m


def svg(tekst, modul=8, margines=4, kolor="#000", tlo="#fff"):
    m = zakoduj(tekst)
    n = len(m)
    rozmiar = (n + margines * 2) * modul
    sciezka = "".join(f"M{(x + margines) * modul},{(y + margines) * modul}h{modul}v{modul}h-{modul}z"
                      for y in range(n) for x in range(n) if m[y][x])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {rozmiar} {rozmiar}" width="{rozmiar}" height="{rozmiar}" '
            f'shape-rendering="crispEdges"><rect width="100%" height="100%" fill="{tlo}"/><path d="{sciezka}" fill="{kolor}"/></svg>')


if __name__ == "__main__":
    import sys
    m = zakoduj(sys.argv[1] if len(sys.argv) > 1 else "https://example.com")
    for wiersz in m:
        print("".join("██" if c else "  " for c in wiersz))
