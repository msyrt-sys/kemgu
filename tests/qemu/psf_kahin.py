#!/usr/bin/env python3
"""[D-748/D-749] Ekran kâhinlerinin ORTAK, KEMGU'dan BAĞIMSIZ parçaları: fikstür kaynağından
font baytları, PSF1/PSF2 ayrıştırma (ilk glif kazanır), glif geri düşmesi (glif → U+FFFD →
'?' → arka dolgu), drivers/ekran/konsol.kem semantiğinin Python modeli ve QMP screendump."""
import re, json, struct, sys
from array import array
from pathlib import Path

def font_baytlari():
    s = Path('drivers/ekran/font_tr16.kem').read_text(encoding='utf-8')
    hex = re.search(r'değişken hex: metin = "([0-9a-f]+)";', s)
    parcalar = re.findall(r'font_parca\(b, "([0-9a-f]+)"\);', s)
    if parcalar:
        b = bytes.fromhex("".join(parcalar))
    elif hex:
        b = bytes.fromhex(hex.group(1))
    else:
        n = int(re.search(r'bayt_sifir\((\d+)\)', s).group(1)); b = bytearray(n)
        for i, v in re.findall(r'yaz_u8\(b, (\d+), (\d+)\);', s): b[int(i)] = int(v)
        b = bytes(b)
    # Ölçüt sabit özettir. Konağın console-setup paketiyle karşılaştırılmaz: Ubuntu 26.04'teki Uni2-Fixed16 başka bir sürümdür.
    import hashlib
    assert hashlib.sha256(b).hexdigest() == 'd9025175dcf18f8b7442009a1870837f6ae974fa9561e9d8dae5eb145566fee7', 'font baytları değişti'
    return b

def psf(d):
    """(genişlik, yükseklik, glif_bayt, veri_ofseti, glif_sayisi, eşleme) — ilk glif kazanır."""
    m = {}
    if d[:2] == b'\x36\x04':
        mode, h = d[2], d[3]; n = 512 if mode & 1 else 256; w, size, off = 8, h, 4
        u = off + n * size
        if mode & 6:
            for g in range(n):
                seq = False
                while True:
                    cp = struct.unpack_from('<H', d, u)[0]; u += 2
                    if cp == 0xFFFF: break
                    if cp == 0xFFFE: seq = True
                    elif not seq: m.setdefault(cp, g)
        else:
            m = {i: i for i in range(n)}
    else:
        magic, ver, hs, flags, n, size, h, w = struct.unpack_from('<8I', d); assert magic == 0x864ab572
        off = hs; u = off + n * size
        if flags & 1:
            for g in range(n):
                e = d.index(b'\xff', u); part = d[u:e].split(b'\xfe')[0]
                for ch in part.decode('utf-8'): m.setdefault(ord(ch), g)
                u = e + 1
        else:
            m = {i: i for i in range(n)}
    return w, h, size, off, n, m

def glif_ciz(img, gen, yuk, font, x0, y0, kod, on, arka):
    d, (w, h, size, off, n, m) = font
    g = m.get(kod, m.get(0xFFFD, m.get(ord('?'), -1))); sb = (w + 7) // 8
    for r in range(h):
        for c in range(w):
            x, y = x0 + c, y0 + r
            if not (0 <= x < gen and 0 <= y < yuk): continue
            p = arka
            if g >= 0 and d[off + g * size + r * sb + c // 8] & (0x80 >> (c % 8)): p = on
            img[y * gen + x] = p

def font_yukle():
    d = font_baytlari(); return d, psf(d)

def gri_metin(metin, on=0xe6eef5, arka=0x17283b):
    font = font_yukle()
    assert all(ord(harf) in font[1][-1] for harf in metin)
    sonuc = [bytearray() for _ in range(32)]
    for harf in metin:
        maske = [0] * (8 * 16)
        glif_ciz(maske, 8, 16, font, 0, 0, ord(harf), 1, 0)

        def ornek(x, y):
            if 0 <= x < 8 and 0 <= y < 16:
                return maske[8 * y + x]
            return 0

        for y, satir in enumerate(sonuc):
            py = (y + .5) / 2 - .5
            y0 = int(py // 1)
            for x in range(16):
                px = (x + .5) / 2 - .5
                x0 = int(px // 1)
                agirlik = sum(
                    ornek(sx, sy) * (1 - abs(px - sx)) * (1 - abs(py - sy))
                    for sx in (x0, x0 + 1) for sy in (y0, y0 + 1)
                )
                satir.extend(int(((on >> b) & 255) * agirlik + ((arka >> b) & 255) * (1 - agirlik) + .5)
                             for b in (16, 8, 0))
    return b''.join(sonuc)


def konsol(metin, sutun, satir, imlec=False, *, ayrinti=False):
    """drivers/ekran/konsol.kem konsol_kod modeli: 10 alt satır, 13 satır başı, 9 sekme (8'e),
    8 geri sil, diğer <32 ve 127 yok sayılır, sütun sonunda kaydırarak satır atla, son satırdan
    sonra yukarı kaydır. Hücre ızgarası (kod listesi) döner."""
    izg = [(32, False)] * (sutun * satir); x = y = 0
    gecmis = []
    hata = False
    def atla():
        nonlocal x, y, izg
        x = 0; y += 1
        if y >= satir:
            if ayrinti:
                gecmis.append(izg[:sutun])
                if len(gecmis) > 64:
                    gecmis.pop(0)
            izg = izg[sutun:] + [(32, False)] * sutun; y = satir - 1
    def yaz(k):
        nonlocal x
        izg[y * sutun + x] = (k, hata); x += 1
        if x >= sutun: atla()
    for i, ch in enumerate(metin):
        if i == 0 or metin[i-1] == '\n':
            hata = metin.startswith(('HATA ', 'KABUK HATA '), i)
        k = ord(ch)
        if k == 10: atla()
        elif k == 13: x = 0
        elif k == 9:
            for _ in range(8 - x % 8): yaz(32)
        elif k == 8:
            if x > 0: x -= 1
            elif y > 0: y -= 1; x = sutun - 1
            else: continue
            izg[y * sutun + x] = (32, False)
        elif k < 32 or k == 127: pass
        else: yaz(k)
    if ayrinti:
        return izg, (x, y), gecmis
    kodlar = [kod for kod, _ in izg]
    return (kodlar, (x, y)) if imlec else kodlar

def screendump(f, yol, yanit):
    f.write(json.dumps({'execute': 'screendump', 'arguments': {'filename': str(yol)}}).encode() + b'\n'); yanit()
    b = Path(yol).read_bytes()
    t = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', b)
    assert t, 'PPM başlığı yok'
    return int(t.group(1)), int(t.group(2)), b[t.end():]

def karsilastir(px, beklenen, gen):
    # Her piksel için üç kanalın farkını tek baytta birleştir.
    if len(px) == 3 * len(beklenen):
        try:
            renkler = beklenen if isinstance(beklenen, array) and beklenen.typecode == 'I' else array('I', beklenen)
        except OverflowError:
            renkler = None
        if renkler is not None and renkler.itemsize == 4:
            ham = renkler.tobytes()
            ust_indis, r, g, b = (3, 2, 1, 0) if sys.byteorder == 'little' else (0, 1, 2, 3)
            ust = ham[ust_indis::4]
            if px[0::3] == ham[r::4] and px[1::3] == ham[g::4] and px[2::3] == ham[b::4] and ust.count(0) == len(ust):
                return 0, None
            # Büyük tamsayılarda XOR ve OR, baytlar arasında taşıma yapmaz.
            # Beklenenin yüksek baytı sıfır değilse o piksel de farklıdır.
            maske = int.from_bytes(ust, "little")
            for kanal, i in enumerate((r, g, b)):
                maske |= (int.from_bytes(px[kanal::3], "little")
                          ^ int.from_bytes(ham[i::4], "little"))
            farklar = maske.to_bytes(len(ust), "little")
            i = len(ust) - len(farklar.lstrip(b"\0"))
            gercek = int.from_bytes(px[3*i:3*i+3], "big")
            return len(ust) - farklar.count(0), (i % gen, i // gen, hex(gercek), hex(beklenen[i]))
    fark = 0; ilk = None
    for i, e in enumerate(beklenen):
        g = (px[3 * i] << 16) | (px[3 * i + 1] << 8) | px[3 * i + 2]
        if g != e:
            fark += 1
            if ilk is None: ilk = (i % gen, i // gen, hex(g), hex(e))
    return fark, ilk

def kabuk_goruntu(akis, girdi='', imlec=None, gen=640, yuk=480, geriye=0):
    """Bağımsız model: çıktı kayar; girdi bir satırda yatay kayar, imleç ters renktir."""
    on,arka=0xFFFFFF,0x102040
    font=font_yukle();fw,fh=font[1][:2];sut,sat=(gen-16)//fw,(yuk-16)//fh
    izg,(_,y),gecmis=konsol(akis,sut,sat,ayrinti=True)
    geriye = min(geriye, len(gecmis))
    imlec=len(girdi) if imlec is None else imlec
    bas=max(0,imlec-(sut-3)) if imlec>=sut-2 else 0
    if geriye:
        izg = ([hucre for satir in gecmis[-geriye:] for hucre in satir] + izg)[:sut*sat]
    else:
        satir=('> '+girdi[bas:]).ljust(sut)[:sut]
        for c,ch in enumerate(satir):izg[y*sut+c]=(ord(ch),False)
    # RGB değerleri 24 bit. Karşılaştırmada tekrar bir milyon Python
    # tamsayısını dönüştürmek yerine aynı sıkı dizinin kopyasını kullan.
    img=array('I', [arka])*(gen*yuk)
    # Hücreler örtüşmez. Aynı glifi aynı renklerde yalnız bir kez hesapla.
    glifler = {}
    for i, (kod, hata) in enumerate(izg):
        r, c = divmod(i, sut)
        ters = not geriye and r == y and c == 2 + imlec - bas
        anahtar = kod, ters, hata
        if anahtar not in glifler:
            hucre = [arka] * (fw * fh)
            on_renk = 0xFF5555 if hata else on
            glif_ciz(hucre, fw, fh, font, 0, 0, kod, arka if ters else on_renk, on if ters else arka)
            glifler[anahtar] = [(j, array('I', hucre[j*fw:(j+1)*fw])) for j in range(fh)
                                if any(v != arka for v in hucre[j*fw:(j+1)*fw])]
        baslangic = (8+r*fh)*gen + 8+c*fw
        for j, renkler in glifler[anahtar]:
            konum = baslangic + j*gen
            img[konum:konum+fw] = renkler
    return img

def ekran_metni(px, gen, yuk, *, kenar=8, arka=0x102040):
    """Kabuk ekranını metne çevir. İmleç hücresi ters renktir; tanınmayan hücre U+FFFD olur."""
    d, (w, h, boy, ofs, _, esleme) = font_yukle()
    sb = (w + 7) // 8
    harfler = {}
    for kod in sorted(esleme):
        bas = ofs + esleme[kod] * boy
        glif = tuple(int.from_bytes(d[bas+r*sb:bas+(r+1)*sb], 'big') >> (8*sb-w) for r in range(h))
        harfler.setdefault(glif, chr(kod) if kod >= 32 else ' ')
    zemin, dolu = arka.to_bytes(3, 'big'), (1 << w) - 1
    satirlar = []
    for y in range(kenar, yuk-kenar-h+1, h):
        satir = []
        for x in range(kenar, gen-kenar-w+1, w):
            glif = []
            for r in range(h):
                ham = px[3*((y+r)*gen+x):3*((y+r)*gen+x+w)]
                glif.append(sum((ham[3*c:3*c+3] != zemin) << (w-1-c) for c in range(w)))
            harf = harfler.get(tuple(glif)) or harfler.get(tuple(dolu ^ g for g in glif)) or '\ufffd'
            satir.append(harf)
        satirlar.append(''.join(satir).rstrip())
    return satirlar

# KEMGU çiziminden bağımsız sabit 7×7 imleç maskesi; save-under tüm ekranla sınanır.
def fare_imleci(px,gen,yuk,x,y):
    mask=('..BWB..','..BWB..','BBBWBBB','WWWWWWW','BBBWBBB','..BWB..','..BWB..')
    assert 0<=x<=gen-7 and 0<=y<=yuk-7
    for j,row in enumerate(mask):
        for i,c in enumerate(row):
            if c!='.':px[(y+j)*gen+x+i]=0xffffff if c=='W' else 0
