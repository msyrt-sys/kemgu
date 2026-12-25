"""Kullanıcı kılavuzundaki komut tablosundan KEMGU yardım modülünü üretir."""
import argparse
import html
from pathlib import Path
import re

KOK = Path(__file__).resolve().parents[2]
KILAVUZ = KOK / 'belgeler/KEMGU_OS_Kullanici_Kilavuzu.md'
VERI = KOK / 'boot/kabuk_yardim.dat'


def tablo():
    kaynak = KILAVUZ.read_text(encoding='utf-8')
    govde = kaynak.split('## Kabuk komut başvurusu\n',1)[1].split('\n## ',1)[0]
    kayitlar = [(ad, html.unescape(metin)) for ad, metin in
               re.findall(r'^\| \x60([\w-]+)\x60 \| ([^|]+) \|$', govde, re.M)]
    adlar = {ad for ad, _ in kayitlar}
    if not adlar or len(adlar) != len(kayitlar):
        raise ValueError('Kılavuz yardım adları boş veya yinelenmiş')
    kabuk = (KOK/'test/ornekler/kem_os_x86_kabuk.kem').read_text(encoding='utf-8')
    dagitim = kabuk.split('işlev kb_tek_komut(',1)[1].split('işlev kb_komut_tek(',1)[0]
    komutlar = set(re.findall(r'bm_esit\(cmd,"([^"]+)"\)', dagitim))
    # Yardım tablosu da kabuğa gömülür. Yalnız seri çıktıyla karşılaştırmak
    # yanlış yazılmış bir komut adını her iki tarafta da doğru sayardı.
    ortak = (KOK/'test/ornekler/kem_os_vfs_ortak.kem').read_text(encoding='utf-8')
    takma = kabuk.split('işlev ks_program_takma(', 1)[1].split('\n}', 1)[0]
    baglar = re.findall(r'bm_esit\(ad,"([^"]+)"\) \{ ver "([^"]+)";', takma)
    komutlar.update(ad for ad, _ in baglar)
    once = kabuk.split('işlev kb_komut_tek(', 1)[1].split('çıplak işlev ks_sanal_no', 1)[0]
    komutlar.update(re.findall(r'bm_esit\(ad,"([^"]+)"\)', once))
    oturum = re.findall(r'bm_esit\((?:oturum_cmd|emir),"([^"]+)"\)', kabuk)
    # Bu kısa yazımların ayrı yardım maddesi yoktur.
    komutlar.update({ad.split()[0] for ad in oturum} - {'gecmis', 'yeniden'})
    komutlar.update(re.findall(r'islevli ve \(bm_esit\(ad,"([^"]+)"\)', ortak))
    programlar = {p.stem for p in (KOK/'test/kullanici').glob('*.kem')}
    eksik = komutlar - adlar
    fazla = adlar - komutlar - programlar
    hatalar = []
    # Dış komut sınıflandırması da gerçek kaynaklarla birlikte güncel kalmalı.
    harici = kabuk.split('işlev kd_harici(', 1)[1].split('] {', 1)[0]
    konular = set(re.findall(r'"([\w-]+)"', harici))
    beklenen = (programlar & adlar) - {'ag', 'cozumle', 'echo', 'saat', 'bicimle', 'bul'}
    if beklenen != konular:
        hatalar.append(f'ELF gerektiren komutlar farklı: {sorted(beklenen ^ konular)}')
    for ad, hedef in baglar:
        if hedef not in konular:
            hatalar.append(f'Geçersiz takma ad hedefi: {ad} → {hedef}')
    if eksik:
        hatalar.append(f'Yardım metni eksik: {", ".join(sorted(eksik))}')
    if fazla:
        hatalar.append(f'Var olmayan komut: {", ".join(sorted(fazla))}')
    if hatalar:
        raise ValueError('\n'.join(hatalar))
    return kayitlar


def uret(kayitlar):
    veri = bytearray()
    for kayit in kayitlar:
        for alan in kayit:
            if '\0' in alan:
                raise ValueError('Kabuk yardım alanı NUL içeriyor')
            veri.extend(alan.encode()+b'\0')
    # Boş komut adı gömülü tablonun sonunu işaretler.
    veri.append(0)
    return veri


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz', action='store_true')
    a = p.parse_args()
    veri = uret(tablo())
    if a.yaz:
        VERI.write_bytes(veri)
    elif not VERI.is_file() or VERI.read_bytes() != veri:
        raise SystemExit('Kabuk yardım modülü kılavuzdan farklı')
    else:
        print('Kabuk yardım modülü kılavuzla eşit')
