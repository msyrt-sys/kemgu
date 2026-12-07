"""Boru ve yönlendirme çıktısını gerçek diskteki baytlardan doğrular."""
import argparse
from hashlib import sha256
from pathlib import Path

from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, sha
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from uefi_kabuk_kahin import keys


class BoruConsole(SurecConsole):
    def input(self,text):
        kabuk = {'$': ('4', 'alt_r'), '?': ('minus', 'shift'), '=': ('0', 'shift')}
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
    c.run('calistir -e deneme.ks', b'basla\nHATA bulunamadi\n')
    c.run('echo $?', b'1\n')
    c.run('calistir deneme.ks', b'basla\nHATA bulunamadi\n1\ndevam\n')
    c.run('echo $?', b'0\n')

    def kullanici_hatasi(veri):
        assert veri.startswith(b'bul [-i] metin [dosya...]\n'), veri
        assert b'cikis=2]\n' in veri, veri
        assert veri.endswith(b'HATA betik cikis 2\n'), veri
        assert b'ulasma' not in veri, veri

    c.run('calistir -e cikis.ks', kullanici_hatasi)
    c.run('echo $?', b'2\n')
    c.run('calistir -e dongu.ks', b'HATA betik derinlik siniri\n')
    c.run('yaz /ev/.kabukrc ayarla YUK=kalici')


def kos(w,tur):
    notlar='ilk\nağaç bir\nson\nağaç iki\n'.encode()
    buyuk=b'kesintisiz baytlar\n'*1401
    dosyalar={p.name:p.read_bytes() for p in (w/'kullanici').glob('*.elf')}
    dosyalar.update({'iz.txt':notlar,'akim.txt':buyuk})
    if tur == 'betik':
        dosyalar.update({
            'deneme.ks': b'  # yorum\r\n\r\necho basla\r\ncat /ev/yok.txt\r\necho $?\r\necho devam',
            'cikis.ks': b'bul\necho ulasma\n',
            'dongu.ks': b'calistir -e dongu.ks\n',
        })
    usb,nvme,sata=imajlar(w,dosyalar)
    bek={}
    ilk={p:sha(p) for p in (nvme.disk,sata.disk)}
    esp = sha256(usb[0].read()).digest() if tur == 'yon' else None
    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,s):
        c=BoruConsole(w,q,p,s)
        c.run('bagla --yazilabilir usb0p2')
        c.run('cd /diskler/usb0p2/bin')
        if tur == 'abi':
            c.run('baslat boruden',b'[boruden.elf pid=1 cikis=0]\n')
        elif tur == 'zincir':
            c.run('kedi < iz.txt | bul ağaç | say > sonuc.txt')
            bek['sonuc.txt']=say('2:ağaç bir\n4:ağaç iki\n'.encode())
            c.run('kedi < iz.txt | bul | say',
                  say(b'bul [-i] metin [dosya...]\n') + b'HATA boru asamasi cikis 2\n')
            c.run('sonuc', b'2\n')
            c.run('echo saglam | say', say(b'saglam\n'))
            c.run('sonuc', b'0\n')
        elif tur == 'dolu':
            c.run('kedi akim.txt | say',say(buyuk))
        elif tur == 'betik':
            betik_kos(c)
            bek['durum.txt'] = b'ikinci\n'
        else:
            c.run('echo ilk > n.txt')
            c.run('echo ikinci >> n.txt')
            c.run('kedi < yok.txt', b'HATA yonlendirme -2\n')
            c.run('echo zarar > /diskler/usb0p1/zarar.txt', b'HATA yonlendirme -30\n')
            c.run('kedi < n.txt',b'ilk\nikinci\n')
            bek['n.txt']=b'ilk\nikinci\n'
            c.run('echo eksik |',b'HATA eksik boru komutu\n')
        c.shutdown()
    if tur == 'betik':
        with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,s):
            c = BoruConsole(w,q,p,s)
            c.run('echo $YUK', b'kalici\n')
            c.shutdown()
    fsck(w,usb[1],tur)
    fat=Fat(usb[1].read())
    for ad,b in bek.items():
        assert fat.get('/BIN/'+ad) == b,(ad,fat.get('/BIN/'+ad),b)
    if tur == 'betik':
        assert fat.get('/.kabukrc') == b'ayarla YUK=kalici'
    if esp is not None:
        assert sha256(usb[0].read()).digest() == esp
    assert all(sha(p) == h for p,h in ilk.items())
    print('BORU OK',tur,flush=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('--tur',choices=('dolu','zincir','yon','abi','betik'))
    a=p.parse_args()
    for tur in ([a.tur] if a.tur else ('dolu','zincir','yon','abi','betik')):
        kos(a.dizin.resolve(),tur)
