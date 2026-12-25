#!/usr/bin/env python3
"""[D-1061] kem_uart_bayt'tan COM1'e giden yolu çağrı grafı üzerinde doğrula.

İşlevin kendi gövdesinde `outb` aramak iki yönde de yanılıyordu. Port erişimi yardımcıda
kalınca kapı kırmızı oluyor, yalnız karalama yazmacı sınaması gömülünce veri yazımı
olmasa da yeşil kalıyordu. Burada komutlar çağrı bağlamıyla izlenir ve şu sıra aranır:
kem_uart_port okunur, LSR `inb` ile alınır, THRE biti (0x20) sınanır, ardından `outb`.
kem_uart_pci_port okununca iz sıfırlanır: ikinci UART'a yazmak COM1 kanıtı değildir.
Yalnız .kem nesnesindeki işlevlere girilir, C sürücüsünün port erişimi sayılmaz.
İz kem_uart_bayt'ın dönüşüne varmalıdır. Panik yolu da COM1'e yazar ama dönmez.
Yolun var olduğunu gösterir, yazılan değeri izlemez.
"""
from collections import deque
import re
import subprocess
import sys

PORT, PCI = 'kem_uart_port', 'kem_uart_pci_port'
THRE = re.compile(r'(?:test|and)[bwl]?\s+\$0x20,|btl?\s+\$0x5,')


def coz(dokum):
    """objdump metnini {adres: (işlev, komut, sonraki adres)} tablosuna çevir."""
    komutlar, girisler, onceki, islev = {}, {}, None, None
    for satir in dokum.splitlines():
        if m := re.match(r'([0-9a-f]+) <(.+)>:$', satir):
            islev, onceki = m[2], None
            girisler[int(m[1], 16)] = islev
        elif islev and (m := re.match(r'\s*([0-9a-f]+):\s+(.*\S)', satir)):
            adres = int(m[1], 16)
            komutlar[adres] = [islev, ' '.join(m[2].split()), None]
            if onceki is not None:
                komutlar[onceki][2] = adres
            onceki = adres
    return komutlar, girisler


def okunan(komut):
    """RIP göreli okumada simge adını ver. Hedefi bellek olan yazım okuma değildir."""
    m = re.search(r'#\s*0x[0-9a-f]+ <([\w.]+)>$', komut)
    return m[1] if m and re.match(r'\S+ -?(?:0x)?[0-9a-f]*\(%rip\),', komut) else None


def yol_bul(dokum, kem_islevleri, giris='kem_uart_bayt'):
    """COM1 veri yazımına giden çağrı zincirini ve `outb` adresini döndür, yoksa None."""
    komutlar, girisler = coz(dokum)
    adresler = {ad: a for a, ad in girisler.items()}
    if giris not in adresler:
        return None
    # (adres, dönüş adresleri, evre). Evre: 0 yok, 1 port, 2 LSR okundu, 3 THRE sınandı,
    # veri yazıldıktan sonra (çağrı zinciri, outb adresi).
    bas = (adresler[giris], (), 0)
    gorulen, sira = {bas}, deque([bas])

    def ekle(adres, yigin, evre):
        durum = (adres, yigin, evre)
        if adres in komutlar and durum not in gorulen:
            gorulen.add(durum)
            sira.append(durum)

    while sira:
        adres, yigin, evre = sira.popleft()
        islev, komut, sonraki = komutlar[adres]
        ad = komut.split()[0]
        simge = okunan(komut)
        if isinstance(evre, tuple):
            pass
        elif simge == PORT:
            evre = 1
        elif simge == PCI:
            evre = 0
        elif ad == 'inb' and evre:
            evre = max(evre, 2)
        elif ad == 'outb' and evre == 3:
            evre = tuple(komutlar[a][0] for a in yigin)+(islev,), adres
        elif ad == 'outb' and evre == 2:
            evre = 1
        elif evre == 2 and THRE.match(komut):
            evre = 3
        m = re.match(r'(call|j\w+)q? (?:0x)?([0-9a-f]+)\b', komut)
        hedef = int(m[2], 16) if m else None
        if ad.startswith('ret'):
            if yigin:
                ekle(komutlar[yigin[-1]][2], yigin[:-1], evre)
            elif isinstance(evre, tuple):
                return evre
            continue
        if ad.startswith('call'):
            cagrilan = girisler.get(hedef)
            zincir = [komutlar[a][0] for a in yigin]+[islev]
            if cagrilan in kem_islevleri and cagrilan not in zincir:
                ekle(hedef, yigin+(adres,), evre)
            else:
                ekle(sonraki, yigin, evre)
            continue
        if m and hedef in komutlar and (komutlar[hedef][0] == islev or komutlar[hedef][0] in kem_islevleri):
            ekle(hedef, yigin, evre)
        if not ad.startswith('jmp') and ad not in ('hlt', 'ud2'):
            ekle(sonraki, yigin, evre)
    return None


def main(elf, nesne):
    dokum = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn', elf], text=True)
    tablo = subprocess.check_output(['llvm-nm', '--defined-only', nesne], text=True)
    kem = {t[2] for s in tablo.splitlines() if len(t := s.split()) == 3 and t[1] in 'Tt'}
    if 'kem_uart_bayt' not in kem:
        raise SystemExit("FAIL: kem_uart_bayt .kem nesnesinden gelmiyor")
    sonuc = yol_bul(dokum, kem)
    if sonuc is None:
        raise SystemExit("FAIL: kem_uart_bayt'tan COM1 veri yazımına (port, LSR inb, THRE, outb) giden yol yok")
    print(f"    {' → '.join(sonuc[0])}: outb 0x{sonuc[1]:x}")


if __name__ == '__main__':
    main(*sys.argv[1:])
