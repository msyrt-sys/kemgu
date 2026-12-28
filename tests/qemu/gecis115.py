"""G56. USB ayrılınca ilk PS/2 basma ve bırakmayı geçişin sekiz noktasına koy."""
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from bekle import bekle
from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from usb_hub_kahin import hmp_agaci
from usb_cikar_tak import komut
from yas115 import bellek_bekle

# Sadece deney çekirdeği. Bekleme, kesme açık HLT ile sonlanır.
DURAK = """
küresel değişken gecis_hedef: tam64=1;
küresel değişken gecis_an: tam64=0;
çıplak işlev gecis_dur(n: tam64) {
    eğer gecis_hedef!=n { ver; }
    değişken t: tam64=ps2_irq_klavye;
    değişken son: tam64=(kem_mmio_oku64(t+8)+2)&1023;
    kem_mmio_yaz64(((&gecis_an) olarak *tam64) olarak tam64,n);
    iken kem_mmio_oku64(t+8)!=son { ks_hlt(); }
    gecis_hedef=0-n;
}
"""
KAYNAK = Path('test/ornekler/kem_os_x86_kabuk.kem')


def derle(w, boz):
    kod = KAYNAK.read_text(encoding='utf-8')
    for ara, yerine in (
        ('işlev kd_hub_olayi(', DURAK+'\nişlev kd_hub_olayi('),
        ('    değişken olay: sonuç<mantıksal,metin> = bh_hub_isle(x,xb);',
         '    eğer kl_indeks()>=0 { gecis_dur(1); }\n'
         '    değişken olay: sonuç<mantıksal,metin> = bh_hub_isle(x,xb);\n'
         '    eğer kl_indeks()>=0 { gecis_dur(2); }'),
        ('    ag_ecm_sec(x,xb);\n    eğer kd_usb_say', '    eğer kl_indeks()<0 { gecis_dur(3); }\n'
         '    ag_ecm_sec(x,xb);\n    eğer kd_usb_say'),
        ('            indeks=kl_indeks(); kl_aygit_degisti(&değişken h,&değişken tr);',
         '''            indeks=kl_indeks();
            eğer indeks<0 { gecis_dur(4); }
            kl_aygit_degisti(&değişken h,&değişken tr);
            eğer indeks<0 { gecis_dur(5); }
            değilse { güvensiz { eğer gecis_hedef<0 { gecis_hedef=1-gecis_hedef; } } }'''),
        ('} değilse eğer ps2_kesme_etkin() {', '} değilse eğer ps2_kesme_etkin() { gecis_dur(6);'),
        ('                        ag_kesme_bekle(); ag_al(); bh_olaylar(); kabuk_usb_fare(ke,satir,&değişken im,x,xb);',
         '                        gecis_dur(7); ag_kesme_bekle(); gecis_dur(8); ag_al(); bh_olaylar(); kabuk_usb_fare(ke,satir,&değişken im,x,xb);'),
    ):
        assert kod.count(ara) == 1, ara
        kod = kod.replace(ara, yerine)
    if boz:
        assert kod.count("gecis_hedef=0-n;") == 1
        kod = kod.replace("gecis_hedef=0-n;", "ps2_kesme_klavye_oku(); gecis_hedef=0-n;")
    kaynak = w/KAYNAK.name
    kaynak.write_text(kod, encoding='utf-8')
    bellek_bekle()
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
        os.environ, UEFI_CALISMA_DIZINI=str(w), UEFI_YALNIZ_DERLE='1',
        UEFI_DERLEYICI='build/codegen', UEFI_KAYNAK=str(kaynak)))


def dene(w):
    usb, nvme, sata = imajlar(w, {})
    bellek_bekle()
    with boot(w, usb[0], nvme, sata, acilis='nvme', hub_derinligi=1, klavye='ps2',
              ag_aygitlari=['-nic', 'none', '-device', 'usb-kbd,id=k0,bus=x.0,port=1.1']) as (q, p, ser):
        c = SurecConsole(w, q, p, ser, disk='NVMe')
        t = c.sayi('ps2_irq_klavye')
        assert t

        def halka():
            return struct.unpack('<QQQ', c.mem(t, 24))

        def hid():
            return struct.unpack('<i', c.mem(c.symbols['kl_hid_indeksi'], 4))[0]

        for i in range(1, 9):
            assert hid() >= 0
            c.key('shift', True)
            r, _, kayip = bekle('Boş halka', halka, lambda v: v[0] == v[1], surec=p)
            q.call('device_del', {'id': f'k{i-1}'})
            bekle('Port boş', lambda: (1, 1) not in hmp_agaci(q), surec=p)
            bekle('Geçiş adımı', lambda: c.sayi('gecis_an'), lambda v: v == i, surec=p)
            assert halka() == (r, r, kayip)
            assert (hid() >= 0) == (i <= 2)
            c.tus_gonder('d', True)
            c.tus_gonder('d', False)
            son = (r+2) % 1024
            bekle('İlk tuş tüketildi', halka, lambda v: v == (son, son, kayip), surec=p)
            assert hid() < 0
            assert [c.mem(t+24+(r+j) % 1024, 1)[0] for j in range(2)] == [0x20, 0xa0]
            c.key('shift', False)
            # İlk d kaybolsa kalan "onanim" donanım raporunu üretemez.
            cevap = komut(c, 'onanim', b'CPU ')
            assert cevap.startswith(b'CPU ') and b'\nUSB ' in cevap, cevap[:160]
            q.call('device_add', dict(driver='usb-kbd', id=f'k{i}', bus='x.0', port='1.1'))
            bekle('USB geri geldi', hid, lambda v: v >= 0, surec=p)
            bekle('Yerel seçim', lambda: c.sayi('gecis_hedef') == i+1, surec=p)
            assert komut(c, 'pwd', b'/ev\n').count(b'/ev\n') == 1
            print('G56', i, 'halka', r, son, 'donanim ve pwd OK', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='g115-') as td:
        w = Path(td).resolve()
        derle(w, '--boz' in sys.argv)
        dene(w)
