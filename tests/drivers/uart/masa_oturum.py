"""H6 aynı masaüstü sürecinde altı uygulama ve kaynak eğrisi."""
from hashlib import sha256
from time import monotonic, time
from pathlib import Path
import json
import os
import secrets
import random
from typing import NamedTuple
import re
import struct

from dalga42_saglam_kahin import bolge_kullanimi
from masa_dayanim import durgun, canli, masa_adresi
from masa_olay import yanit
from masa_temel import temel
from omur86 import Egri, olc
from masaustu_denetle import incele
from surec_kahin import fiziksel_cerceve_haritasi


class Olcum(NamedTuple):
    pid: int
    cekirdek: int
    kullanici: int
    cekirdek_ust: int
    kullanici_ust: int
    masa_kalici: int
    cekirdek_kalici: int
    kabuk: int
    bos: int
    fd: int


def ornekle(s, m, elf):
    # Tek süreçte tüm açık tanıtıcıları KsvFd tablosundan sayan kabuk komutu.
    durum = s.komut('sistem durum')
    satir = re.search(rb'SAYFA bos kullanilan tepe (\d+) \d+ \d+\nKAYNAK surec fd soket 1 (\d+) 0\n', durum)
    assert satir and b'SON COKME yok' in durum, durum[-600:]
    bos, fd = map(int, satir.groups())

    def ornek(tablo, etkin):
        fark = masa_adresi(tablo, etkin)
        def oku(adres, boy):
            return m.oku(adres+fark, boy)

        _, sayi = fiziksel_cerceve_haritasi(m.oku, m.sayi('uefi_surec_ayirici'))
        assert sayi == bos, (sayi, bos)
        return Olcum(m.sayi('ks_masa_pid'), canli(m, m.adres), canli(m, elf, fark),
                     m.sayi('kem_bump')-m.adres['__heap_start'],
                     int.from_bytes(oku(elf['kem_bump'], 8), 'little')-elf['__heap_start'],
                     bolge_kullanimi(oku, elf['kem_global_bolge']),
                     bolge_kullanimi(m.oku, m.adres['kem_global_bolge']),
                     bolge_kullanimi(m.oku, m.adres['kabuk_tur_bolge']), bos, fd)
    return durgun(m, ornek)


def denetle(o, ilk, ikinci):
    assert o.pid == ilk.pid > 0 and o.bos == ilk.bos > 0 and o.fd == 0, o
    assert 0 < o.cekirdek <= o.cekirdek_ust <= 32 << 20, o
    assert 0 < o.kullanici <= o.kullanici_ust <= 8 << 20, o
    assert o.kullanici == ilk.kullanici and o.masa_kalici == ilk.masa_kalici > 0, o
    assert o.cekirdek_kalici == ilk.cekirdek_kalici > 0, o
    # Kabuk komutları geçici blok kullanır. İkinci turda tüm pencere
    # yuvaları yeniden kullanılmıştır. İki yığın da aynı sınırda kalmalı.
    if ikinci:
        assert o.cekirdek_ust == ikinci.cekirdek_ust, (ikinci, o)
        assert o.kullanici_ust == ikinci.kullanici_ust, (ikinci, o)


def kare_oku(m, elf):
    # Turdaki son fare karesi. Ölçekleme sunumun içindedir.
    def oku(tablo, etkin):
        fark = masa_adresi(tablo, etkin)
        p, = struct.unpack('<Q', m.oku(elf['masa_kare_profili']+fark, 8))
        assert p
        sira, girdi, duzen, ciz, sun, olcek = struct.unpack('<6Q', m.oku(p+fark, 48))
        dilim, = struct.unpack_from('<Q', tablo, etkin[0]+184)
        assert min(girdi, duzen, ciz, sun) > 0 and olcek <= sun
        return sira, girdi+duzen+ciz+sun, dilim
    return durgun(m, oku)


def oturum_olc(s, oku, m, elf, govde, dakika):
    if dakika < 0:
        raise ValueError('SURE_DK negatif olamaz')
    yanit(s, 'masa kayit ac', b'MASA KAYIT ACIK')
    kayit = []
    yol = None
    if os.environ.get('H6_KAYIT') == '1':
        from kabul_turu import komut, ornek
        from kabul_egilim import karar, sureklilik
        if dakika < 1 or 'masa_kare_profili' not in elf:
            raise ValueError('H6_KAYIT için dakika ve kare profili gerekli')
        kimlik = 'z89'+secrets.token_hex(6)
        yol = Path('build/kabul89')/(kimlik+'.jsonl')
        yol.parent.mkdir(exist_ok=True)
        yol.touch(exist_ok=False)
        print('BAŞTAN başlıyor, önceki kayıtlar korunuyor', yol, flush=True)
        komut(s, 'yaz /ram/'+kimlik+' '+kimlik)
    tohum = os.environ.get('H6_TOHUM')
    rastgele = None
    if tohum is not None:
        tohum = int(tohum)
        rastgele = random.Random(tohum)
        print('H6 TOHUM', tohum, flush=True)
    bas = monotonic()
    tur = 0
    ikinci = None
    hedef = sha256(govde).hexdigest()
    print('H6 SÜTUN tur saniye', *Olcum._fields, 'gövde_sha256 tam_sha256', flush=True)
    egri = Egri(s, m, elf)
    once = 0
    if 'masa_kare_profili' in elf:
        from bekle import vcpu_saati
        cpu = vcpu_saati(m.q)
        print('H6 KARE SÜTUN tur sıra tsc dilim vcpu_sn', flush=True)
    # Pencere yuvaları ilk turda doluyor. H6 ilk turu da denetler.
    while (tur < 1+4*egri.n or monotonic()-bas < dakika*60 or
           (yol and len(kayit) < dakika)):
        tur += 1
        temel(s, oku, govde, lambda ad: egri.kaydet(ad, tur-1), rastgele)
        v = oku()
        ozet = sha256(v[:len(govde)]).hexdigest()
        assert ozet == hedef and v.startswith(govde), (tur, ozet, hedef)
        o = ornekle(s, m, elf)
        print('H6 TUR', tur, round(monotonic()-bas, 3), *o, ozet, sha256(v).hexdigest(), flush=True)
        if 'masa_kare_profili' in elf:
            sira, tsc, dilim = kare_oku(m, elf)
            assert sira > once, (sira, once)
            once = sira
            print('H6 KARE', tur, sira, tsc, dilim, cpu(), flush=True)
        if tur == 1:
            ilk = o
        elif tur == 2:
            ikinci = o
        denetle(o, ilk, ikinci)
        # Her tur H6 TUR/KARE, her dakika Dalga 87'nin gerçek seri sayaçları.
        # Bir dakika kaçarsa sureklilik eksikliği yakalar, ara değer uydurulmaz.
        if yol and len(kayit) < dakika and monotonic()-bas >= 60*(len(kayit)+1):
            satir = ornek(s, kimlik, len(kayit)+1)
            olc(s, m, elf).kaydet(satir)
            assert o.kullanici == satir['kullanici_heap']
            assert (o.pid, o.bos, o.fd) == (satir['pid'], satir['bos_cerceve'], satir['acik_fd'])
            satir.update(gecen_sn=round(monotonic()-bas, 3), zaman=time(),
                         masa_tur=tur, kare_tsc=tsc, kare_sira=sira)
            if tohum is not None:
                satir['tohum'] = tohum
            sureklilik(kayit[-1] if kayit else None, satir)
            kayit.append(satir)
            with yol.open('a', encoding='utf-8') as f:
                print(json.dumps(satir, ensure_ascii=False), file=f, flush=True)
                os.fsync(f.fileno())
            print('H6 ÖRNEK', satir, flush=True)
    if yol:
        komut(s, 'sil /ram/'+kimlik)
        sonuc = karar(kayit, dakika)
        print('H6 KARAR', json.dumps(sonuc, ensure_ascii=False), flush=True)
        if sonuc['durum'] == 'KIRMIZI':
            raise ValueError('Masaüstü kaynak eğilimi kırmızı')
    egri.bitir(('Görüntüleyici', 'Dosyalar', 'Düzenle', 'Ayarlar', 'Görev', 'Terminal'))


def gunluk(yol):
    rapor = incele(yol, qemu=True)
    # Elle açılan imajda ilk istemden hemen sonra otomatik açılışın
    # kapalı olduğu doğrulandı. Aynı bildirim ikinci kez bile gelemez.
    assert not rapor.eksik and len(rapor.yasak) == 1, rapor.ozet()
    assert re.fullmatch(r'\d+: MASAUSTU ATLANDI otomatik acilis kapali', rapor.yasak[0]), rapor.ozet()
    print('H6 elle açılış doğrulandı, oturumda panik ve yasak satır 0')
