"""Boru ve yönlendirme çıktısını gerçek diskteki baytlardan doğrular."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess

from bekle import vcpu_saati
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, sha
from dalga32_kilitle_kahin import kilit_elfi, kilit_kos
from dalga32_betik_kahin import DOSYALAR as UZUN_BETIKLER, uzun_betik_kos
from surec_elf import CODEGEN
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys


class BoruConsole(SurecConsole):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.komut_saati = vcpu_saati(self.q)

    def input(self,text):
        kabuk = {'"': ('grave_accent', None), '+': ('4', 'shift'), '$': ('4', 'alt_r'), '#': ('3', 'alt_r'), '!': ('1', 'shift'),
                 '?': ('minus', 'shift'), '=': ('0', 'shift'), '*': ('minus', None),
                 '%': ('5', 'shift'), '&': ('6', 'shift'),
                 '(': ('8', 'shift'), ')': ('9', 'shift'), ';': ('backslash', 'shift'),
                 '{': ('7', 'alt_r'), '}': ('0', 'alt_r'),
                 ',': ('backslash', None), '[': ('8', 'alt_r'), ']': ('9', 'alt_r'), '^': ('3', 'shift'), '~': ('bracket_right', 'alt_r'),
                 'ü': ('bracket_right', None), 'ö': ('comma', None), '_': ('equal', 'shift')}
        for c in text+'\n':
            if c in kabuk:
                self.vurus(*kabuk[c])
            elif c in '<>|':
                mod = {'<':None,'>':'shift','|':'alt_r'}[c]
                self.vurus('less',mod)
            else:
                k,shift={'-':('equal',False)}.get(c,keys(c))
                self.vurus(k,'shift' if shift else None)


def say(b):
    return f'satir={b.count(bytes([10]))} kelime={len(b.split())} bayt={len(b)}\n'.encode()

DALGA52_BETIK_DOSYALARI = {
    'd52-bilesik.ks': """islev sayim {
  kedi < $1 | say >> dalga52.txt
}
ayarla DEVAM=1
iken koşul $DEVAM -eq 1
  için DOSYA içinde d52-b.txt d52-yok.txt d52-a.txt {
    eğer koşul -f $DOSYA
      sayim $DOSYA
    değilse
      echo bulunamadı:$DOSYA
    son
  }
  ayarla DEVAM=0
son
echo durum:$DEVAM
""".encode(),
    'd52-donus.ks': """islev hata_kodu {
  dön 7
}
hata_kodu
echo ulaşılmamalı
""".encode(),
    'd52-a.txt': b'bir iki\n',
    'd52-b.txt': b'uzun metin\nikinci satir\n',
}


def dalga52_betik_kos(c):
    c.run('calistir -e d52-bilesik.ks', 'bulunamadı:d52-yok.txt\ndurum:0\n'.encode())
    c.run('echo $?', b'0\n')
    c.run('calistir -e d52-donus.ks', b'HATA betik satir 4: betik cikis 7\n')
    c.run('echo $?', b'7\n')
    print('DALGA52 BETIK OK', flush=True)
    return {'dalga52.txt': say(DALGA52_BETIK_DOSYALARI['d52-b.txt']) + say(DALGA52_BETIK_DOSYALARI['d52-a.txt'])}


def betik_kos(c):
    c.run('ayarla AD=ağaç')
    c.run('echo $AD', 'ağaç\n'.encode())
    c.run('ayarla AD=ikinci')
    c.run('ortam', b'AD=ikinci\n')
    c.run('ayarla 3AD=x', b'HATA ayarla AD=deger\n')
    c.run('echo $?', b'1\n')
    c.run('echo $?', b'0\n')
    c.run('echo $YOK', b'\n')
    c.run('ayarla DOSYA=durum.txt')
    c.run('echo $AD > $DOSYA')
    c.run('kedi < $DOSYA', b'ikinci\n')
    c.run('calistir -e deneme.ks', b'basla\nHATA betik satir 4: bulunamadi\n')
    c.run('echo $?', b'1\n')
    c.run('calistir deneme.ks', b'basla\nHATA betik satir 4: bulunamadi\n1\ndevam\n')
    c.run('echo $?', b'0\n')

    def kullanici_hatasi(veri):
        assert veri.startswith(b'bul [-i|-E] desen [dosya...]\n'), veri
        assert b'cikis=2]\n' in veri, veri
        assert veri.endswith(b'HATA betik satir 1: betik cikis 2\n'), veri
        assert b'ulasma' not in veri, veri

    c.run('calistir -e cikis.ks', kullanici_hatasi)
    c.run('echo $?', b'2\n')
    c.run('calistir -e dongu.ks', b'HATA betik satir 1: betik derinlik siniri\n')
    c.run('calistir -e akis.ks iki uc', b'2:iki:uc:\nolmadi\nbir\niki\n1:uc\n2:iki\n')
    c.run('cd /diskler/usb0p2/bin')
    c.run('calistir -e eksik.ks', b'HATA betik satir 2: betik son eksik\n')
    c.run('calistir -e sonsuz.ks', b'HATA betik satir 1: betik adim siniri\n')
    c.run('echo $?', b'1\n')
    c.run('mkdir /ram/joker')
    c.run('yaz /ram/joker/b.txt ikinci')
    c.run('yaz /ram/joker/a.txt ilk')
    c.run('yaz /ram/joker/.gizli.txt gizli')
    c.run('echo /ram/joker/*.txt', b'/ram/joker/a.txt /ram/joker/b.txt\n')
    c.run('cat /ram/joker/*.txt', b'ilk\nikinci\n')
    c.run('echo /ram/joker/yok*.txt', b'/ram/joker/yok*.txt\n')
    c.run('echo /ram/joker/*.txt | say', say(b'/ram/joker/a.txt /ram/joker/b.txt\n'))
    c.run('yaz /ev/.kabukrc ayarla YUK=kalici')


METIN_GIRDI = {
    'utf.txt': 'çığ\nağaç\nağaç\n\nİş\tiki\nağaç bir\nağaç'.encode(),
    'eski.txt': 'baş\nsilinecek\nortak\nçığ\nson\nkapanış'.encode(),
    'yeni.txt': 'baş\nortak\nağaç\nson\nek\nkapanış\n'.encode(),
    'uzun.txt': ('ağaç\nçığ\n' * 600).encode(),
}


def metin_kos(c, w, secim):
    girdi = w / 'gnu'
    girdi.mkdir(exist_ok=True)
    for ad, veri in METIN_GIRDI.items():
        (girdi / ad).write_bytes(veri)
    bek = {}

    def karsilastir(ad, komut, argv, stdin='utf.txt', kod=0, boru=False):
        ham = METIN_GIRDI[stdin] if stdin else None
        yerel = 'C.UTF-8' if argv[0] in ('wc', 'grep') else 'C'
        sonuc = subprocess.run(argv, input=ham, capture_output=True, cwd=girdi,
                              env={**os.environ, 'LC_ALL': yerel}, check=False)
        assert sonuc.returncode == kod, (argv, sonuc.stderr)
        cikis = f'{ad}.txt'
        seri = f'HATA boru asamasi cikis {kod}\n'.encode() if kod and boru else b''
        c.run(f'{komut} > {cikis}', seri)
        c.run('echo $?', f'{kod}\n'.encode())
        bek[cikis] = sonuc.stdout

    if secim in (None, 'wc'):
        karsilastir('wcout', 'kedi < utf.txt | wc', ['wc'])
        karsilastir('wcw', 'wc -w < utf.txt', ['wc', '-w'])
        karsilastir('wcc', 'wc -c utf.txt', ['wc', '-c', 'utf.txt'], None)
        c.run('wc yok.txt > hata.txt', b'HATA wc dosya\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'head'):
        karsilastir('headout', 'kedi < utf.txt | head -n 2', ['head', '-n', '2'])
        karsilastir('headson', 'head -n 99 < utf.txt', ['head', '-n', '99'])
        c.run('head -n x < utf.txt > hata.txt', b'HATA head [-n adet] [dosya]\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'tail'):
        karsilastir('tailout', 'kedi < utf.txt | tail -n 2', ['tail', '-n', '2'])
        karsilastir('tailson', 'tail -n 0 < utf.txt', ['tail', '-n', '0'])
        c.run('tail -n x < utf.txt > hata.txt', b'HATA tail [-n 0..16384] [dosya]\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'sort'):
        karsilastir('sortout', 'kedi < utf.txt | sort', ['sort'])
        c.run('sort yok.txt > hata.txt', b'HATA sort dosya\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'uniq'):
        karsilastir('uniqout', 'kedi < utf.txt | uniq', ['uniq'])
        c.run('uniq yok.txt > hata.txt', b'HATA uniq dosya\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'grep'):
        karsilastir('grepout', 'kedi < utf.txt | grep ^ağa.$', ['grep', '-E', '^ağa.$'])
        karsilastir('grepyok', 'grep zzz < utf.txt', ['grep', '-E', 'zzz'], kod=1)
        karsilastir('grepuzun', 'grep ^ağa.$ < uzun.txt', ['grep', '-E', '^ağa.$'], 'uzun.txt')
        c.run('grep [ < utf.txt > hata.txt', b'HATA grep desen\n')
        c.run('echo $?', b'2\n')
    if secim in (None, 'diff'):
        karsilastir('diffout', 'kedi < eski.txt | diff - yeni.txt',
                    ['diff', '-', 'yeni.txt'], 'eski.txt', kod=1, boru=True)
        karsilastir('diffayni', 'diff - utf.txt < utf.txt', ['diff', '-', 'utf.txt'])
        c.run('diff utf.txt yok.txt > hata.txt', b'HATA diff dosya\n')
        c.run('echo $?', b'2\n')
    bek['hata.txt'] = b''
    return bek


ORTAK = ('dolu', 'zincir', 'yon')


def komutlar(c, tur, buyuk, w, secim):
    bek = {}
    if tur == 'abi':
        c.run('baslat boruden',b'[boruden.elf pid=1 cikis=0]\n')
        kilit_kos(c)
    elif tur == 'zincir':
        c.run('kedi < iz.txt | bul ağaç | say > sonuc.txt')
        bek['sonuc.txt']=say('2:ağaç bir\n4:ağaç iki\n'.encode())
        c.run('kedi < iz.txt | bul | say',
              say(b'bul [-i|-E] desen [dosya...]\n') + b'HATA boru asamasi cikis 2\n')
        c.run('sonuc', b'2\n')
        c.run('echo saglam | say', say(b'saglam\n'))
        c.run('sonuc', b'0\n')
    elif tur == 'dolu':
        c.run('kedi akim.txt | say',say(buyuk))
    elif tur == 'betik':
        betik_kos(c)
        c.run('cd /diskler/usb0p2/bin')
        bek.update(dalga52_betik_kos(c))
        uzun_betik_kos(c)
        bek['durum.txt'] = b'ikinci\n'
    elif tur == 'metin':
        bek.update(metin_kos(c,w,secim))
    else:
        c.run('echo ilk > n.txt')
        c.run('echo ikinci >> n.txt')
        c.run('kedi < yok.txt', b'HATA yonlendirme -2\n')
        c.run('echo zarar > /diskler/usb0p1/zarar.txt', b'HATA yonlendirme -30\n')
        c.run('kedi < n.txt',b'ilk\nikinci\n')
        bek['n.txt']=b'ilk\nikinci\n'
        c.run('echo eksik |',b'HATA eksik boru komutu\n')
    return bek


def ara_denetle(c, usb, dosyalar, bek, bos):
    # Sonraki tur aynı girdileri görmeli. Zincirin çıktısı ayrı bir addadır,
    # hem burada hem S5 sonrasında diskte denetlenir.
    c.run('pwd', b'/diskler/usb0p2/bin\n')
    c.run('ls /ram')
    assert c.bos_cerceve() == bos, 'Boru süreci çerçeve bıraktı'
    c.run('sync')
    fat = Fat(usb[1].read())
    girisler = fat.get('/BIN')
    assert set(girisler) - {'.', '..'} == dosyalar.keys() | bek.keys(), 'Beklenmeyen boru dosyası'
    for ad, veri in {**dosyalar, **bek}.items():
        k, boy, dizin = girisler[ad]
        assert not dizin and boy == len(veri) and (fat.chain(k)[:boy] if boy else b'') == veri, ad


def kos(w,tur, secim=None):
    turlar = ORTAK if tur is None else (tur,)
    notlar='ilk\nağaç bir\nson\nağaç iki\n'.encode()
    buyuk=b'kesintisiz baytlar\n'*1401
    dosyalar={p.name:p.read_bytes() for p in (w/'kullanici').glob('*.elf')}
    dosyalar.update({'iz.txt':notlar,'akim.txt':buyuk})
    if tur == 'abi':
        dosyalar['kilitle.elf']=kilit_elfi(w)
    if tur == 'betik':
        dosyalar.update(UZUN_BETIKLER)
        dosyalar.update(DALGA52_BETIK_DOSYALARI)
        dosyalar.update({
            'deneme.ks': b'  # yorum\r\n\r\necho basla\r\ncat /ev/yok.txt\r\necho $?\r\necho devam',
            'cikis.ks': b'bul\necho ulasma\n',
            'dongu.ks': b'calistir -e dongu.ks\n',
            'akis.ks': (
                'echo $#:$1:$2:$3\n'
                + 'eğer cd /bulunmaz\necho hatali\ndeğilse\necho olmadi\nson\n'
                + 'ayarla YOL=/\niken cd $YOL\n'
                + '  eğer cd /ev\n    echo bir\n  değilse\n    echo hatali\n  son\n'
                + '  echo $1\n  ayarla YOL=/bulunmaz\nson\n'
                + 'calistir -e /diskler/usb0p2/bin/alt.ks $2\necho $#:$1\n'
            ).encode(),
            'alt.ks': b'echo $#:$1\n',
            'eksik.ks': 'echo yan_etki\neğer cd /\n'.encode(),
            'sonsuz.ks': b'iken ayarla SABIT=1\nson\n',
        })
    if tur == 'metin':
        dosyalar.update(METIN_GIRDI)
    usb,nvme,sata=imajlar(w,dosyalar)
    bek={}
    ilk={p:sha(p) for p in (nvme.disk,sata.disk)}
    esp = sha256(usb[0].read()).digest() if 'yon' in turlar else None
    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,s):
        c=BoruConsole(w,q,p,s)
        bos = c.bos_cerceve()
        for kip in turlar:
            c.run('bagla --yazilabilir usb0p2')
            c.run('cd /diskler/usb0p2/bin')
            bek.update(komutlar(c, kip, buyuk, w, secim))
            if kip != turlar[-1]:
                ara_denetle(c, usb, dosyalar, bek, bos)
                fsck(w, usb[1], kip)
                assert all(sha(p) == h for p,h in ilk.items())
                assert sha256(usb[0].read()).digest() == esp
                c.run('cd /ev')
        c.shutdown()
    if tur == 'betik':
        with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,s):
            c = BoruConsole(w,q,p,s)
            c.run('echo $YUK', b'kalici\n')
            c.shutdown()
    fsck(w,usb[1],turlar[-1])
    fat=Fat(usb[1].read())
    for ad,b in bek.items():
        assert fat.get('/BIN/'+ad) == b,(ad,fat.get('/BIN/'+ad),b)
    if tur == 'betik':
        assert fat.get('/.kabukrc') == b'ayarla YUK=kalici'
    if esp is not None:
        assert sha256(usb[0].read()).digest() == esp
    assert all(sha(p) == h for p,h in ilk.items())
    for kip in turlar:
        print('BORU OK',kip,flush=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    turlar = (*ORTAK, 'abi', 'betik', 'metin')
    p.add_argument('--tur',choices=turlar)
    p.add_argument('--metin-araci',choices=('wc','head','tail','sort','uniq','grep','diff'))
    a=p.parse_args()
    if a.tur:
        kos(a.dizin.resolve(), a.tur, a.metin_araci)
    else:
        from functools import partial
        from parca208 import ayri_disk, birlikte

        # Dolu, zincir ve yönlendirme aynı diskte ara denetimlerle sürer.
        isler = {'ortak' if tur is None else tur: partial(kos, tur=tur, secim=a.metin_araci)
                 for tur in (None, 'abi', 'betik', 'metin')}
        if os.environ.get('KEMGU_QEMU_SMP', '1') == '1':
            from dalga54_elf import kos as elf_kos
            from dalga55_korpus import kos as korpus_kos
            from dalga56_korpus import korpus_kos as yeni_korpus
            from dalga57_korpus import korpus_kos as kesir_korpus
            from dalga57_derle import kos as derle_kos
            isler.update(elf54=lambda w: elf_kos(w, Path(CODEGEN), BoruConsole),
                         korpus55=lambda w: korpus_kos(w, Path(CODEGEN)),
                         korpus56=lambda w: yeni_korpus(w, Path(CODEGEN)),
                         kesir57=lambda w: kesir_korpus(w, Path(CODEGEN)),
                         derle57=lambda w: derle_kos(w, Path(CODEGEN)))
        birlikte('boru', {ad: partial(ayri_disk, a.dizin.resolve(), islev)
                          for ad, islev in isler.items()})
