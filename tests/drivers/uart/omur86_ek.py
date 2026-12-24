"""H4 uzun koşusu. /ev FAT bölümündeki ek kabuk uygulamaları, ağ aygıtı yok."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from bozuk86 import cikti, ev_oturumu, goruntu
from dalga42_masaustu_kahin import duvar_ornekleri
from dalga58_pxe import derle
from omur86 import Egri, KISA, UZUN
from surec_elf import derle as elf


T = '/ev/veri/t.txt'
# Komut satırı, beklenen sonuç kodu ve seri çıktı tanığı.
KOMUT = {
    'ag': ('arayuzler', 0, r'IPv4 127\.0\.0\.1/8'),
    'bicimle': ('--metin elma', 0, 'elma'),
    'cevir': ('a b < '+T, 0, 'byvb'),
    'cozumle': ('127.0.0.1', 0, r'127\.0\.0\.1'),
    'diff': (T+' /ev/veri/a.txt', 1, 'ayva'),
    'fark': (T+' /ev/veri/a.txt', 1, 'ayva'),
    'guven': ('listele', 0, 'Güven deposu CA sayısı 0'),
    'herbiri': ('echo < '+T, 0, 'ayva'),
    'izin': ('', 0, 'IZIN ELF'),
    'kemgu': ('--token /ev/veri/t.kem', 0, r'TAMSAYI\t1\t1\t0\t2'),
    'kilitle': ('paylasimli '+T+' 0', 0, 'KILIT ALINDI'),
    'merhaba': ('deneme', 2, 'deneme'),
    'notlar': ('listele', 0, ''),
    'paralel': ('1', 0, 'ASAL TOPLAM 1 2063689'),
    'paket': ('liste', 1, 'paket hata -2'),
    'ping': ('127.0.0.1 1 10 100', 1, 'HATA ICMP soketi'),
    'resim': ('dondur 90 /ev/veri/a.png /ev/veri/son.bmp', 0, ''),
    'tee': ('/ev/veri/y.txt < '+T, 0, 'ayva'),
    'teshis': ('127.0.0.1 4040 10', 1, 'teshis hata -105'),
}

# Dış eş ya da sürekli hizmet gerektiren araçlarda yalnız giriş ve çıkış.
YARDIM = {
    'indir': ('', 2, 'indir '),
    'nc': ('', 2, 'nc '),
    'sohbet': ('', 2, 'sohbet '),
    'ssh': ('--yardim', 0, 'ssh '),
    'ssh-anahtar': ('--yardim', 0, 'ssh-anahtar uret'),
    'sunucu': ('', 2, 'sunucu http'),
    'tftp': ('', 2, 'tftp al'),
    'tls': ('', 2, 'tls dene'),
}
EKRAN = {
    'goster': ('/ev/veri/a.png', ('q',)),
    'daha': (T, ('q',)),
    'ciz': ('', ('q',)),
    'dosyalar': ('/ev/veri', ('q',)),
    'duzenle': (T, ('ctrl', 'q')),
    'kelime_avi': ('7', ('esc',)),
    'yilan': ('', ('q',)),
}


def dene(s, m, ad, arg, kod, desen, tuslar=None):
    # Yönlendirme kabuğun kendi program çözümlemesinden geçer.
    if ad in ('cevir', 'tee', 'herbiri'):
        yanit = cikti(s.komut(ad+' '+arg))
        assert yanit == desen+'\n' and cikti(s.komut('echo $?')) == str(kod)+'\n', (ad, yanit)
        return
    komut = ('calistir /ev/bin/'+ad+'.elf '+arg).rstrip()
    veri = goruntu(s, m, komut, tuslar) if tuslar else s.komut(komut, sure=15)
    yanit = cikti(veri)
    son = re.search(r'\['+re.escape(ad)+r'\.elf pid=[1-9]\d* cikis='+str(kod)+r'\]\n\Z', yanit)
    assert son, (ad, yanit[-240:])
    if desen:
        assert re.search(desen, yanit[:son.start()]), (ad, yanit[-240:])
    elif not tuslar:
        assert son.start() == 0, (ad, yanit[-240:])


# Bunlar kabuk uygulaması değil, kendi kâhinlerinden özel bir uyaran
# bekleyen veya bilerek hata veren sınama yükleri. Yeni ELF sessizce atlanmasın.
SINAMA = {
    'agacden', 'agakim', 'bolme', 'boruden', 'buyukelf', 'dalga43_gorev_yuku',
    'dalga50_izin_olcum', 'dalga50_oturum_tanik', 'ekranden', 'ext2_dolu_deney',
    'isden', 'izden', 'izlemeyuk', 'kaynakden', 'metin_esit', 'ortamden',
    'sinyal', 'smpden', 'soketdeney', 'surecden', 'tus', 'yazdene',
}


def kos(w):
    adlar = set(KOMUT) | set(YARDIM) | set(EKRAN)
    tumu = {p.stem for p in Path('test/kullanici').glob('*.kem')}
    gruplar = [KISA, UZUN, KOMUT, YARDIM, EKRAN, SINAMA, {'masaustu'}]
    kayitli = set().union(*gruplar)
    assert tumu == kayitli, tumu ^ kayitli
    assert sum(map(len, gruplar)) == len(tumu)
    with ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(derle, w, 'codegen')]
        for ad in sorted(adlar | {'echo'}):
            isler.append(havuz.submit(elf, 'build/codegen', Path('test/kullanici')/(ad+'.kem'), w/(ad+'.elf')))
        for islem in isler:
            islem.result()
    programlar = {ad+'.elf': (w/(ad+'.elf')).read_bytes() for ad in sorted(adlar | {'echo'})}
    dosyalar = {'a.txt': b'armut\n', 't.txt': b'ayva\n',
                'a.png': duvar_ornekleri()[0][1], 't.kem': b'42\n'}
    with ev_oturumu(w, programlar, dosyalar) as (s, m):
        egri = Egri(s, m)
        for tur in range(4*egri.n+1):
            print('H4 /ev tur', tur, flush=True)
            for ad, args in {**KOMUT, **YARDIM}.items():
                dene(s, m, ad, *args)
                egri.kaydet(ad, tur)
            for ad, (arg, tuslar) in EKRAN.items():
                dene(s, m, ad, arg, 0, '', tuslar)
                egri.kaydet(ad, tur)
        egri.bitir(adlar)
        print('H4 /ev', len(adlar), 'uygulama geçti')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='omur86-') as tmp:
        kos(Path(tmp).resolve())
