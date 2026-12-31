"""Dalga 261 olay bekleme noktası ve Dalga 207 tek çekirdekli komut sayacı."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa261')
from masa import KAYNAK, bekle, degis, eklenti, kaynak, m, oku

# Set 1 kodları klavye_tr.kem, değiştiriciler Shift=1 Ctrl=2 Alt=4.
# Her satır bir iş. Yardımcı açılışı ilk başlık tuşundan önce yap.
ISLER = [
    ('baslik', [(57, 4)], 'm.sekme==1'),
    ('ileri', [15], 'm.sekme==2'),
    ('geri', [(15, 1)], 'm.sekme==1'),
    ('don', [1], 'm.sekme==0'),
    ('isaret', [(338, 4)], 'h.tus_imleci'),
    ('hizli', [(333, 2)], 'm.fare_x==64'),
    ('ince', [(336, 1)], 'm.fare_y==1'),
    ('birak', [1], 'değil h.tus_imleci'),
    ('soru', [339], 't.kutu.tur==KUTU_ONAY'),
    ('vazgec', [15], 't.kutu.basili==KUTU_VAZGEC'),
    ('sag', [333], 't.kutu.basili==0'),
    ('sol', [331], 't.kutu.basili==KUTU_VAZGEC'),
    ('ters', [(15, 1)], 't.kutu.basili==0'),
]


def kur(w, kod):
    p = w/'masaustu.kem'
    p.write_text(kod, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    return m.disk_kur(w, {'bin': {elf.name: elf.read_bytes()},
                          'ayarlar': {'sistem.cfg': b'ekran=1280x800\nsaat_dilimi=+03:00\n'}}, yonetici=True)


def olc(w, s, ek_isler=()):
    isler = ISLER + list(ek_isler)
    adlar = [ad for ad, _, _ in isler]
    assert len(set(adlar)) == len(adlar) == 13 + len(ek_isler)
    kod = kaynak(s, isler, False)
    # Ayarlar penceresini ilk sayaç çiftinin dışında hazırla.
    kod = degis(kod, 'değişken sira135: tam64=0;', """değişken sira135: tam64=0;
    eğer değil masa_uygulama_ac(&değişken m,oturumlar,MENU_AYARLAR,masa_cwd,"",is,erisim) { ver 80; }
    masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
    eğer değil masa_arka_ciz(&değişken h,&m,baglam) { ver 81; }""")
    disk = kur(w, kod)
    ek, say = eklenti(w, adlar)
    with m.kabuk_ac(w/'q', Path('build/kem_os.img').resolve(), True, disk=disk,
                    ek=('-device', 'virtio-keyboard-device', '-no-reboot', *ek)) as (k, q, _):
        assert not q.call('query-mice') and len(q.call('query-cpus-fast')) == 1
        assert not q.call('query-kvm')['enabled']
        m.yonetici_giris(k)
        b = bekle('ölçüm', k.seri.read_bytes, lambda v: b'BITTI261\n' in v or b'RET261 kalici' in v, surec=k.surec)
    assert b.count(b'GIRIS HAZIR') == b.count(b'BITTI261\n') == 1
    sonuc = re.findall(r'(OK|RET)261 (\w+)\n', b.decode(errors='replace'))
    assert [ad for _, ad in sonuc] == adlar, sonuc
    for (durum, ad), (n, agir) in zip(sonuc, say(), strict=True):
        print(durum, ad, n, agir)
    return [ad for durum, ad in sonuc if durum != 'OK']


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='ol278-') as td:
        hata = olc(Path(td).resolve(), oku(KAYNAK))
        assert not hata, hata
