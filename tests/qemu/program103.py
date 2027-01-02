"""Aynı FAT girdileriyle iki kabukta bütün kullanıcı ELF'lerini karşılaştır."""
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from bekle import BeklemeAsimi, bekle
from dalga43_arm import EK, tus
from dalga43_profil import surec_sayfalari
from smp_kahin import sayac, semboller
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole

KAYNAKLAR = sorted(Path('test/kullanici').glob('*.kem'))
GIRDI = {'g.txt': b'bir iki uc\n', 'k.kem': 'işlev ana() -> tam32 { ver 0; }\n'.encode()}
ARG = {ad: '/ev/veri/g.txt' for ad in ('head', 'tail', 'wc', 'kedi', 'sort', 'uniq', 'say')}
ARG.update(echo='bir iki', hesap='4+3', merhaba='iki', kemgu='--check /ev/veri/k.kem',
           dosyalar='/ev/veri', duzenle='/ev/veri/g.txt', sinyal='sonlandir',
           grep='iki /ev/veri/g.txt', diff='/ev/veri/g.txt /ev/veri/g.txt')


GRAFIK = {'dosyalar': 66, 'duzenle': 66, 'ekranden': 65, 'kaynakden': 55, 'saat': 66, 'tus': 55}


def girdi(q, ad, arm):
    if ad == 'ekranden':
        for bas in (False, True):
            olay = []
            for eksen, uzaklik, boy in [('x', 12, 640), ('y', 7, 400)]:
                v = round(uzaklik*32767/(boy-1)) if bas else 0
                olay.append({'type': 'abs' if arm else 'rel', 'data': {
                    'axis': eksen, 'value': v if arm else uzaklik if bas else -uzaklik}})
            if bas:
                olay.append({'type': 'btn', 'data': {'button': 'left', 'down': True}})
            q.call('input-send-event', {'events': olay})
    elif ad == 'tus':
        tus(q, 'a', 'shift')
        tus(q, 'bracket_left')
    elif ad == 'duzenle':
        tus(q, 'q', 'ctrl')
    else:
        tus(q, 'q' if ad == 'dosyalar' else 'a')


def arm_etkilesim(c, q, w, img, ad):
    sim = semboller(img.with_suffix('.elf'))

    def kayit():
        tablo = sayac(q, w, sim['ael_isler'])
        return sayac(q, w, tablo) if tablo else 0

    if ad in ARKA:
        hazir, eylem = ARKA[ad]
        c.komut(komut(ad)+' &', b'pid=1\n')
        kanal = sayac(q, w, kayit()+96)
        bekle(ad, lambda: sayac(q, w, kanal+16), lambda n: n >= len(hazir), surec=c.surec)
        c.komut(eylem, b'')
        b = c.komut('bekle %1')
        bitis = re.fullmatch(rb'(.*)\['+ad.encode()+rb'\.elf pid=1 cikis=(\d+)\]\n', b, re.S)
        assert bitis, b
        return bitis[1], bitis[2]+b'\n'
    ham = komut(ad).encode()+b'\n'
    c.yaz(ham)

    def hazir():
        r = kayit()
        if r and sayac(q, w, r+72) == GRAFIK[ad]:
            return 'girdi'
        if c.seri.read_bytes()[c.konum:].endswith(ISTEM):
            return 'son'

    if bekle(ad, hazir, surec=c.surec) == 'girdi':
        girdi(q, ad, True)
    b = c.bekle(ISTEM)
    assert b.startswith(ham), b
    return b[len(ham):-len(ISTEM)]


ARKA = {'sinyal': (b'SINYAL HAZIR\n', 'oldur -SONLANDIR 1'),
        'isden': (b'IS HAZIR\n', 'baslat uyandir104')}


def komut(ad):
    if ad == 'isden':
        return 'baslat isden'
    return 'baslat '+ad+' '+ARG.get(ad, '--yardim')


def kaynaklar():
    if any(p.stem == 'isden' for p in KAYNAKLAR):
        return [*KAYNAKLAR, Path('tests/qemu/uyandir104.kem')]
    return KAYNAKLAR


def programlar(w):
    return {p.stem+'.elf': (w/(p.stem+'.elf')).read_bytes() for p in kaynaklar()}


def arm(kok, w):
    sonuc = {}
    for p in KAYNAKLAR:
        with TemporaryDirectory(dir=kok) as td:
            ad = p.stem
            veri = {'bin': programlar(w), 'veri': GIRDI}
            img = Path('build/kem_os.img').resolve()
            ek = EK if ad in GRAFIK else ()
            with kabuk_ac(Path(td)/'a', img, ad in GRAFIK,
                          dosyalar=veri, ek=(*ek, '-no-reboot')) as (c, q, _):
                try:
                    sinir = 130 if ad == 'dalga43_gorev_yuku' else 8
                    if ad in ARKA:
                        sonuc[ad] = arm_etkilesim(c, q, Path(td), img, ad)
                        print('ARM', ad, sonuc[ad], flush=True)
                        continue
                    if ad in GRAFIK:
                        b = arm_etkilesim(c, q, Path(td), img, ad)
                    else:
                        b = c.komut(komut(ad), sure=sinir)
                    durum = c.komut('sonuc')
                    sonuc[ad] = b, durum
                except BeklemeAsimi:
                    sonuc[ad] = None
                print('ARM', ad, str(sonuc[ad])[:240], flush=True)
    return sonuc


def x86_arka(w, usb, nvme, sata, ad):
    ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=ag, smp=1) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        hazir, eylem = ARKA[ad]
        c.input(komut(ad)+' &')
        ilk = bekle(ad, lambda: c.output()[len(c.expected):],
                    lambda b: hazir in b and b'KABUK_HAZIR\n' in b, surec=p)
        istem = b'KABUK_HAZIR\n'
        assert ilk.count(istem) == 1 and ilk.replace(istem, b'') == b'pid=1\n'+hazir, ilk
        c.expected += ilk
        c.input(eylem)
        son = bekle(ad, lambda: c.output()[len(c.expected):],
                    lambda b: b'bitti cikis=' in b and b'KABUK_HAZIR\n' in b, surec=p)
        assert son.count(istem) == 1, son
        metin = son.replace(istem, b'')
        if ad == 'isden':
            # Kabuk, satır sonu olmayan arka plan çıktısını iş bildiriminden ayırır.
            yardimci = b'[uyandir104.elf pid=2 cikis=0]\n'
            assert metin.count(yardimci) == 1, metin
            metin = metin.replace(yardimci, b'')
        es = re.fullmatch(rb'(.*)\[1\] '+ad.encode()+rb'\.elf bitti cikis=(\d+)\n', metin, re.S)
        assert es, metin
        cikti = es[1].removesuffix(b'\n') if ad == 'isden' else es[1]
        c.expected += son
        c.input('bekle 1')
        bitis = bekle(ad, lambda: c.output()[len(c.expected):],
                      lambda b: b'KABUK_HAZIR\n' in b, surec=p)
        assert bitis == b'['+ad.encode()+b'.elf pid=1 cikis='+es[2]+b']\n'+istem, bitis
        c.expected += bitis
        c.shutdown()
        return ilk.replace(istem, b'')[6:]+cikti, es[2]+b'\n'


def tam_yardim(seri):
    # Kısa kılavuz kapısında olmayan konuları, tüm ELF'lerin zaten kurulu
    # olduğu bu imajda karşılaştır. İkinci bir derleme veya açılış gerekmez.
    from dalga27_yardim import tablo
    from yardim_kayit import imaj_konulari

    satirlar = tablo()
    adlar = imaj_konulari([p.stem+'.elf' for p in kaynaklar()])
    assert sorted(adlar) == sorted(ad for ad, _ in satirlar)
    for ad, metin in satirlar:
        # Kabuk çok baytlı harfi ancak son bayttan sonra yankılar.
        satir = ('yardim '+ad).encode()
        seri.gonder(satir)
        seri.bekle(b'> '+satir, 10)
        seri.gonder(b'\r')
        gelen = seri.bekle(b'KABUK_HAZIR\n', 20)
        assert gelen == ('\n'+metin+'\nKABUK_HAZIR\n').encode(), (ad, gelen)
    print('Tam imajda kılavuzla eşit yardım yanıtı', len(adlar), flush=True)


def x86(w):
    sonuc = {}
    usb, nvme, sata = imajlar(w, programlar(w), dosyalar=GIRDI)
    for p in KAYNAKLAR:
        if p.stem in ARKA:
            sonuc[p.stem] = x86_arka(w, usb, nvme, sata, p.stem)
            print("X86", p.stem, sonuc[p.stem], flush=True)
    diger = [p for p in KAYNAKLAR if p.stem not in ARKA]
    while len(sonuc) < len(KAYNAKLAR):
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  ag_aygitlari=('-nic', 'none'), smp=1) as (q, p, ser):
            c = SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                seri = SeriAkis(p, f)
                for kaynak in (k for k in diger if k.stem not in sonuc):
                    ad = kaynak.stem
                    try:
                        sinir = 130 if ad == 'dalga43_gorev_yuku' else 8
                        ham = komut(ad).encode()
                        for i, tus in enumerate(ham, 1):
                            seri.gonder(bytes([tus]))
                            seri.bekle(b'> '+ham[:i], 5)
                        seri.gonder(b'\r')
                        son = b'KABUK_HAZIR\n'
                        if ad in GRAFIK:
                            def hazir():
                                ham = ser.read_bytes()[f.tell():]
                                if son in ham:
                                    return 'son'
                                if ad == 'ekranden' and b'EKRAN_HAZIR' not in ham:
                                    return None
                                if any(d == 7 for _, d, _ in surec_sayfalari(c)):
                                    return 'girdi'
                            if bekle(ad, hazir, surec=p) == 'girdi':
                                girdi(q, ad, False)
                        b = seri.bekle(son, sinir)[1:-len(son)]
                        durum = seri_komut(seri, 'sonuc')[1:-len(son)]
                        bitis = rb'\['+re.escape(ad.encode())+rb'\.elf pid=[0-9]+ cikis='+re.escape(durum.strip())+rb'\]\n$'
                        b, adet = re.subn(bitis, b'', b)
                        assert adet == 1, (ad, b, durum)
                        sonuc[ad] = b, durum
                    except BeklemeAsimi:
                        sonuc[ad] = None
                    print('X86', ad, str(sonuc[ad])[:240], flush=True)
                    if sonuc[ad] is None:
                        break
                else:
                    tam_yardim(seri)
                    c.expected = c.output()
                    c.shutdown()
    return sonuc


def karsilastir(a, x):
    assert set(a) == set(x) == {p.stem for p in KAYNAKLAR}
    assert a['merhaba'] == x['merhaba'] == (b'/ev/bin/merhaba.elf\niki\n', b'2\n')
    for ad, beklenen in {
            'cozumle': (b'HATA DNS -2\n', b'1\n'),
            'soketdeney': (b'', b'2\n'),
            'dosyalar': (b'', b'0\n'), 'duzenle': (b'', b'0\n'), 'saat': (b'', b'0\n'),
            'kaynakden': (b'', b'17\n'), 'ekranden': (b'EKRAN_HAZIR\n', b'0\n'),
            'isden': ('IS HAZIR\narka çıktı'.encode(), b'7\n'),
            'sinyal': (b'SINYAL HAZIR\nSINYAL 15\nSINYAL DONDU\n', b'0\n'),
            'tus': (b'SAAT OK\nTUS_HAZIR\nTUS 42 0 1 1\nTUS 30 65 1 1\n'
                    b'TUS 30 65 0 1\nTUS 42 0 0 0\nTUS 26 287 1 0\n', b'0\n')}.items():
        assert a[ad] == x[ad] == beklenen, (ad, a[ad], x[ad])
    fark = {ad for ad in a if a[ad] is None or a[ad] != x[ad]}
    for ad in sorted(fark):
        print('FARK', komut(ad), 'ARM', a[ad], 'x86', x[ad])
    print('Aynı çıktı ve kod', len(a)-len(fark), '/', len(a), flush=True)
    assert not fark, fark
    for ad, beklenen in {'echo': b'bir iki\n', 'hesap': b'7\n', 'boruden': b'',
                         'buyukelf': b'', 'kemgu': b'OK\n', 'kedi': GIRDI['g.txt']}.items():
        assert a[ad] == x[ad] == (beklenen, b'0\n'), (ad, a[ad], x[ad])


def kos(derleyici):
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): program103')
        return
    if not shutil.which('qemu-system-x86_64'):
        print('ATLANDI (qemu-system-x86_64 yok): program103')
        return
    with TemporaryDirectory(dir='build', prefix='p103-') as td:
        kok = Path(td).resolve()
        x = kok/'x'
        x.mkdir()
        cekirdek_derle(x, derleyici, CEKIRDEK)
        for p in kaynaklar():
            for dizin, hedef in ((x, False), (kok/'a', True)):
                derle(derleyici, p, dizin/(p.stem+'.elf'), arm=hedef)
        karsilastir(arm(kok, kok/'a'), x86(x))


if __name__ == '__main__':
    kos(sys.argv[1])
