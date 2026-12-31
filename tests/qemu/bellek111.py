"""H4. Aynı ELF içinde ısınmadan sonra süreç ve çekirdek tepelerini ayrı ölç."""
import argparse
from pathlib import Path
import re
from struct import unpack_from
from tempfile import TemporaryDirectory

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, derle, imajlar, kabuk_ac
from arm_kabuk_parite import ISTEM
from bekle import bekle
from dalga42_saglam_kahin import bolge_kullanimi, semboller as elf_sembolleri
from surec_kahin import kullanici_bellek
from yigin105 import kullanici_okuyucu, tek_is
from smp_kahin import sayac, semboller

ISINMA = 256
ADLAR = ('nc', 'ssh', 'duzenle', 'masaustu')
BOLUM = Path(__file__).with_suffix('.kem.in').read_text(encoding='utf-8').split('// --- ')
EK = dict(s.split('\n', 1) for s in BOLUM[1:])


def kaynak(ad, adet):
    def degistir(s, eski, yeni):
        assert s.count(eski) == 1, (ad, eski)
        return s.replace(eski, yeni)

    s = Path('test/kullanici', ad+'.kem').read_text(encoding='utf-8')
    if ad == 'duzenle':
        # Olay kaynağı dışında gerçek düzenleme, geçmiş ve çizim döngüsü.
        s = degistir(s, 'iken doğru {\n        eğer sis_olay_bekle(p,3,-1) < 0 { ver 6; }', '''
    değişken n111: tam64=0;
    iken doğru {
        olcu_dur(n111,p);
        eğer n111==ISINMA111+ADET111 { ver 0; }
        kag_koy(p,0,1); kag_koy(p,3,1); kag_koy(p,4,0);
        eğer n111%2==0 { kag_koy(p,1,30); kag_koy(p,2,97); }
        değilse { kag_koy(p,1,14); kag_koy(p,2,0); }
        n111=n111+1;''')
    else:
        s = degistir(s, 'işlev kullanici_main(', 'işlev olcu_asli(') + '\n' + EK[ad]
        if ad == 'nc':
            s = degistir(s, 'sis_tus_bekle(p)', '0')
    return s+f'\nsabit ISINMA111: tam64={ISINMA};\nsabit ADET111: tam64={adet};\n'+BOLUM[0]


def hazirla(w, arm, adet, adlar=ADLAR):
    dosya = {}
    for ad in adlar:
        yol = w/(ad+'.kem')
        yol.write_text(kaynak(ad, adet), encoding='utf-8')
        elf = yol.with_suffix('.elf')
        derle('build/codegen', yol, elf, arm=arm)
        dosya[elf.name] = elf.read_bytes()
    return dosya


def olc(w, q, seri, p, say, komut, baslat, bitir, adet, adlar, *, c=None, sim=None):
    arm = c is None

    def anlik(elf):
        # Kullanıcı yalnız sıra numarasını bildirir. Ölçümler aynı duruşta
        # kendi sayfa tablolarından okunur (yigin105 ve dalga42_saglam_kahin).
        q.call('stop')
        try:
            if arm:
                oku = kullanici_okuyucu(q, w, tek_is(q, w, sim))
            else:
                tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
                yuvalar = [unpack_from('<5Q', tablo, i*272+160) for i in range(8)]
                cr3, = (y[4] for y in yuvalar if y[0] in (1, 2, 5, 7, 8))

                def oku(va, boy):
                    return kullanici_bellek(c, cr3, va, boy)
            tepe = int.from_bytes(oku(elf['kem_bump'], 8), 'little')
            assert elf['__heap_start'] < tepe <= elf['__heap_end']
            return (*say(), tepe, bolge_kullanimi(oku, elf['kem_global_bolge']))
        finally:
            q.call('cont')

    def fark(ad, ilk, son):
        delta = son[0]-ilk[0], ilk[1]-son[1], son[2]-ilk[2], son[3]-ilk[3]
        print(f'BELLEK111 {ad} iş={adet} çekirdek={delta[0]} çerçeve={delta[1]} ELF={delta[2]} bölge={delta[3]}', flush=True)
        return delta

    sonuclar = {}
    for ad in adlar:
        # ARM'de havuz ilk ELF açılırken kurulur (kem_surec_hw, AEL_ADET).
        bos = say()[1]
        if arm and bos == 0:
            bos = 3584
        elf = elf_sembolleri(w/(ad+'.elf'))
        konum = seri.stat().st_size
        baslat(ad+(' /ev/veri/a.txt' if ad == 'duzenle' else ''))
        for islem in (['masaustu', 'tarayici'] if ad == 'masaustu' else [ad]):
            ornekler = []
            for n in (0, ISINMA, ISINMA+adet):
                def oku():
                    return seri.read_bytes()[konum:]

                def geldi(v):
                    if b'PANIK' in v or b'KABUK_HAZIR' in v or ISTEM in v:
                        raise AssertionError((islem, v[-250:]))
                    return re.search(rb'OLCU111 (\d+)\r?\n', v)

                v = bekle(islem, oku, geldi, sure=45, surec=p, bildirim=seri, ilerleme=len)
                assert int(geldi(v)[1]) == n, (n, v)
                ornekler.append(anlik(elf))
                konum += len(v)
                q.call('send-key', {'keys': [{'type': 'qcode', 'data': 'a'}], 'hold-time': 5})
            sonuclar[islem] = fark(islem, *ornekler[1:])
        bitir()
        assert say()[1] == bos, (ad, bos, say())

    # x86 kabuğu 512 KiB eşikli tahliyeyle çalışır. İlk devri de
    # görmeden alınan tepe farkı, serbest listeyi sızıntı sayar.
    isinma = 1024 if not arm and adet >= 1000 else min(adet, ISINMA)
    for i in range(isinma+adet):
        if i == isinma:
            ilk = say()
        komut()
    sonuclar['kabuk'] = fark('kabuk', (*ilk, 0, 0), (*say(), 0, 0))
    return sonuclar


def kos(w, arm, adet, adlar):
    print('ARM64' if arm else 'x86_64', flush=True)
    dosya = hazirla(w, arm, adet, adlar)
    if arm:
        img = Path('build/kem_os.img').resolve()
        sim = semboller(img.with_suffix('.elf'))
        with kabuk_ac(w/'vm', img, True, dosyalar={'bin': dosya, 'veri': {'a.txt': b'ab'}},
                      ek=('-no-reboot', '-device', 'virtio-keyboard-device')) as (s, q, _):
            def say():
                return tuple(sayac(q, w, sim[k]) for k in ('kem_bump', 'ael_bos'))

            def bitir():
                s.bekle(ISTEM)
                s.komut('sonuc', b'0\n')

            return olc(w, q, s.seri, s.surec, say, lambda: s.komut('echo a', b'a\n'),
                       lambda ad: s.yaz(f'baslat {ad}\n'.encode()), bitir, adet, adlar, sim=sim)

    cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    usb, nvme, sata = imajlar(w, dosya, dosyalar={'a.txt': b'ab'})
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)

        def say():
            return c.sayi('kem_bump'), c.bos_cerceve()

        with ser.open('rb') as f:
            f.seek(0, 2)
            s = SeriAkis(p, f)

            def bitir():
                b = s.bekle(b'KABUK_HAZIR\n', 15)
                assert b' cikis=0]' in b, b

            def komut():
                s.gonder(b'echo a\r')
                b = s.bekle(b'KABUK_HAZIR\n', 15)
                assert b.endswith(b'> echo a\na\nKABUK_HAZIR\n'), b

            return olc(w, q, ser, p, say, komut, lambda ad: c.input('baslat '+ad),
                       bitir, adet, adlar, c=c)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=['aarch64', 'x86_64'])
    ap.add_argument('--adet', type=int, default=1000)
    ap.add_argument('--ad', nargs='+', choices=ADLAR, default=ADLAR)
    a = ap.parse_args()
    assert a.adet > 0 and a.adet % 2 == 0
    with TemporaryDirectory(dir='build', prefix='b111-') as tmp:
        # Kısa kapının koşmadığı kolu yine de derle: uzun koşuda bayat kaynak ortaya çıkıyordu.
        hazirla(Path(tmp).resolve(), a.mimari == 'aarch64', a.adet, [x for x in ADLAR if x not in a.ad])
        son = kos(Path(tmp).resolve(), a.mimari == 'aarch64', a.adet, a.ad)
        for ad, (cekirdek, cerceve, elf, bolge) in son.items():
            assert cekirdek <= 128*1024 and (cerceve, elf, bolge) == (0, 0, 0), (ad, son)
