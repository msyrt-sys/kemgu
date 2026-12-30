"""Gerçek x86_64 GOP üzerinde tam masaüstü sunumunu kullanıcı komutlarıyla ölç."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from olcek import KAYNAK, ORAN, bekle, degis, m, oku
from olc import eklenti, screendump

OLC = '''
        değilse {
            için oran270: [100,125,150,200] {
                erisim.sistem.arayuz_olcegi=oran270;
                saat=123456;
                erisim.ekran_degisti=doğru;
                eğer değil masa_boyut_degistir(&değişken m,&değişken erisim,is) { ver 81; }
                h.iz=0;
                masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
                masa_profil_saat();
                eğer değil masa_arka_ciz(&değişken h,&m,baglam) veya
                    değil masa_cubuk(&m,&h,olay+64,is,saat,durum,olcum,oturumlar,erisim.ses) { ver 82; }
                masa_profil_saat();
                sis_metin("CIZ270 "); kag_satir(tam_metin(oran270 olarak tam64));
                değişken bekle270: mantıksal=doğru;
                iken bekle270 {
                    eğer sis_terminal_olay(olay,500)<0 { ver 88; }
                    eğer sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,1)==28 { bekle270=yanlış; }
                }
            }
            kag_satir("SON270"); ver 0;
        }
'''


def denetle(sonuc):
    # 692ec92f1 sürümünde ölçülen ilk doğru kare. Ölçekli çizimlerde
    # en az %3 düşüş, birim ölçekte en çok %3 değişim beklenir.
    satirlar = oku(Path(__file__).with_name('taban.tsv')).splitlines()[1:]
    assert list(sonuc) == ORAN
    for satir, o in zip(satirlar, ORAN, strict=True):
        oran, once, ozet = satir.split('\t')
        n, rgb = sonuc[o]
        assert int(oran) == o and rgb == ozet, ('GOP piksel', o, rgb)
        tavan = int(once)*(103 if o == 100 else 97)//100
        assert 0 < n <= tavan, ('GOP komut', o, n, tavan)


def boz(sonuc):
    for o, (n, rgb) in sonuc.items():
        for beklenen, bozuk in [('GOP piksel', (n, f'{int(rgb, 16)^1:064x}')),
                                 ('GOP komut', (n*10, rgb))]:
            try:
                denetle({**sonuc, o: bozuk})
            except AssertionError as hata:
                assert hata.args[0][:2] == (beklenen, o)
            else:
                raise AssertionError(('Sessiz bozma', beklenen, o))


def olc(w, s):
    p = w/'masaustu.kem'
    p.write_text(degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', OLC), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf)
    ek, say = eklenti(w, ORAN)
    ozet = {}
    m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
    disk, bolum = m.kurulu_imaj(w)
    sata = m.imaj(w, 'sata.img', 32*2048)
    m.veri_yukle(w, bolum, {'ayarlar': {'sistem.cfg': b'arayuz_olcegi=100\n'},
                            '': {elf.name: elf.read_bytes()}})
    with m.boot(w, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                smp=1, gop_coz=(2560, 1440), qemu_ek=ek) as (q, proc, ser):
        c = m.acilis_konsolu(w, q, proc, ser)
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        bilgi = dict(re.findall(rb'^BILGI (\d+) (\d+)$', ser.read_bytes(), re.M))
        assert (bilgi[b'5'], bilgi[b'6']) == (b'2560', b'1440'), bilgi
        c.input('baslat /ev/masaustu.elf oturum')
        for o in ORAN:
            bekle('kare', ser.read_bytes, lambda b: f'CIZ270 {o}\n'.encode() in b, sure=35, surec=proc)
            g, h, ham = screendump(q.f, w/'kare.ppm', q.response)
            assert (g, h, len(ham)) == (2560, 1440, 2560*1440*3)
            ozet[o] = sha256(ham).hexdigest()
            print('RGB270', o, ozet[o], flush=True)
            c.vurus('ret')
        b = bekle('GOP', ser.read_bytes, lambda b: b'SON270\n' in b, sure=45, surec=proc)
        assert list(map(int, re.findall(rb'CIZ270 (\d+)\n', b))) == ORAN
    sonuc = {}
    for oran, (n, agir) in zip(ORAN, say(), strict=True):
        assert n > 0
        print('GOP270', oran, n, agir)
        sonuc[oran] = n, ozet[oran]
    return sonuc


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='g270-') as td:
        if not __debug__ or len(sys.argv) > 2:
            raise RuntimeError('Denetimler açık olmalı. İsteğe bağlı tek argüman kaynak yolu.')
        sonuc = olc(Path(td).resolve(), oku(Path(sys.argv[1]) if len(sys.argv) > 1 else KAYNAK))
        if len(sys.argv) == 1:
            denetle(sonuc)
            boz(sonuc)
            print('GOP270 OK dört kare, sekiz bozma')
