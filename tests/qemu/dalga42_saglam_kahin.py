"""QEMU'da kullanıcı süreci hatasını ve masaüstü belleğini ölç."""
import argparse
import csv
from pathlib import Path
from random import Random
import struct
import subprocess
from time import monotonic, sleep

from dalga12_kahin import boot
from dalga33_pencere_kahin import git, uygulamayi_kapat
from dalga42_masaustu_kahin import dugme_bekle, ekran, tus_vur, uygulama_hucre
from surec_elf import derle
from surec_imaj import imajlar
from surec_kahin import SurecConsole, kullanici_bellek


def semboller(elf):
    satirlar = subprocess.check_output(['nm', '-an', str(elf)], text=True).splitlines()
    adlar = {'__heap_start', '__heap_end', 'kem_bump', 'kem_bos', 'kem_global_bolge'}
    return {a[2]: int(a[0], 16) for s in satirlar if len(a := s.split()) == 3 and a[2] in adlar}


def bolge_kullanimi(oku, adres):
    b, = struct.unpack('<Q', oku(adres, 8))
    n = 0
    if b:
        b, = struct.unpack('<Q', oku(b, 8))
        while b:
            b, _, boy = struct.unpack('<3Q', oku(b, 24))
            n += boy
    return n


def bos_baytlar(oku, bas, son, serbest):
    iade = 0
    bloklar = set()
    while serbest:
        assert bas <= serbest < son and serbest not in bloklar, hex(serbest)
        bloklar.add(serbest)
        boy, serbest = struct.unpack('<2Q', oku(serbest, 16))
        iade += boy
    return iade


def anlik_bellek(c, adresler, *, bos_cekirdek=False, ek_ornek=None):
    c.q.call('stop', {})
    try:
        if bos_cekirdek and 'HLT=1' not in c.q.call('human-monitor-command', {'command-line': 'info registers'}):
            return None
        # KXS_KAYIT_BOYU ve CR3 ofseti, çekirdeğin dilim tablosundan okunur.
        tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8 * 272)
        yuvalar = [struct.unpack_from('<5Q', tablo, y * 272 + 160) for y in range(8)]
        etkin = [y for y in yuvalar if y[0] in (1, 2, 5, 7, 8)]
        if len(etkin) != 1 or etkin[0][0] != 7:
            return None
        cr3 = etkin[0][4]

        def oku(sanal, boy):
            return kullanici_bellek(c, cr3, sanal, boy)

        bump, = struct.unpack('<Q', oku(adresler['kem_bump'], 8))
        serbest, = struct.unpack('<Q', oku(adresler['kem_bos'], 8))
        bas = adresler['__heap_start']
        assert bas < bump <= adresler['__heap_end'], (hex(bas), hex(bump))
        iade = bos_baytlar(oku, bas, bump, serbest)
        cekirdek_bas = c.symbols['__heap_start']
        cekirdek_boy = c.heap()
        cekirdek_iade = bos_baytlar(c.mem, cekirdek_bas, cekirdek_bas + cekirdek_boy, c.sayi('kem_bos'))
        sonuc = (cekirdek_boy, c.bos_cerceve(), bump - bas, bump - bas - iade,
                 bolge_kullanimi(oku, adresler['kem_global_bolge']),
                 bolge_kullanimi(c.mem, c.symbols['kem_global_bolge']), cekirdek_boy - cekirdek_iade)
        return (*sonuc, *ek_ornek()) if ek_ornek is not None else sonuc
    finally:
        c.q.call('cont', {})


def masa_bellek(c, adresler, *, ek_ornek=None):
    son = monotonic() + 10
    # Arenaların değiştirildiği bir olay ortasında örnek alma.
    while monotonic() < son:
        sonuc = anlik_bellek(c, adresler, ek_ornek=ek_ornek)
        if sonuc is not None:
            return sonuc
        sleep(0.05)
    raise AssertionError('Masaüstü girdi beklemeye dönmedi')


def dene(c, elf, sure, csv_yol, ornek):
    bas = len(c.output())
    komut = 'baslat masaustu terminal 2'
    c.input(komut)
    a, b = (1,64,64), (2,192,128)
    ekran(c, (a,b), 2, (0,0), {1:['> '],2:['> ']}, 'hata öncesi iki pencere')
    c.input('calistir /diskler/usb0p2/bin/ariza.elf')
    yol = ekran(c, (a,), 1, (0,0), {1:['> ']}, 'yalnız hatalı pencere kapandı')
    if ornek:
        ornek.write_bytes(yol.read_bytes())
    c.input('echo saglam')
    uygulama_hucre(c, 72, 108, 'saglam')
    assert not any(k in c.output()[bas:] for k in (b'PANIK', b'KERNEL PANIC'))

    r = Random(42)
    sayac = 0
    adresler = semboller(elf)
    assert len(adresler) == 5, adresler
    hazirlik = masa_bellek(c,adresler)
    print(f'DALGA42 BELLEK ısınma öncesi {hazirlik}',flush=True)
    c.input('calistir /diskler/usb0p2/bin/ariza.elf isin')
    uygulama_hucre(c,72,188,'isinma')
    uygulama_hucre(c,72,204,'> ')

    # Rastgele girişte aynı hücreye iki kez denk gelmek zamana bağlı.
    # Geçmiş satırındaki sözcük seçimini doğrudan da ölç.
    once = masa_bellek(c, adresler)[4]
    git(c, 84, 114)
    for _ in range(6):
        dugme_bekle(c, True)
        dugme_bekle(c, False)
    sonra = masa_bellek(c, adresler)[4]
    assert once == sonra, ('çift tıkta kalıcı bölge büyüdü', once, sonra)

    def olay():
        nonlocal sayac
        tur=r.randrange(8)
        if tur in (0,1,2):
            git(c,r.randrange(16,620),r.randrange(16,320))
        elif tur in (3,4):
            git(c,r.randrange(78,206),r.randrange(96,202))
            dugme_bekle(c,True)
            if tur==4:
                git(c,r.randrange(89,250),r.randrange(104,200))
            dugme_bekle(c,False)
        elif tur==5:
            tus_vur(c,r.choice(('left','right','up','down','pgup','pgdn','backspace')))
        elif tur==6:
            tus_vur(c,r.choice(('a','b','i','s','z','spc','ret')))
        else:
            tus_vur(c,'c','ctrl')
        sayac += 1

    for _ in range(64):
        olay()
    baslangic=monotonic()
    ornekler=[]
    sonraki=baslangic
    with csv_yol.open('w', encoding='utf-8', newline='') as dosya:
        yaz=csv.writer(dosya)
        yaz.writerow(('saniye','olay','cekirdek_heap','bos_cerceve','masa_ayrilan','masa_kullanim',
                      'masa_kalici','cekirdek_kalici','cekirdek_kullanim'))
        while True:
            simdi=monotonic()
            if simdi>=sonraki or simdi>=baslangic+sure:
                ornek=masa_bellek(c,adresler)
                yaz.writerow((round(simdi-baslangic,3),sayac,*ornek)); dosya.flush()
                ornekler.append(ornek)
                print(f'DALGA42 BELLEK {simdi-baslangic:.1f} sn giriş={sayac} ölçüm={ornek}',flush=True)
                assert not any(k in c.output()[bas:] for k in (b'PANIK', b'KERNEL PANIC', b'cikis=3]'))
                sonraki=simdi+15
            if simdi>=baslangic+sure:
                break
            olay()
            sleep(0.25)
    ilk, son=ornekler[0],ornekler[-1]
    assert ilk[1]==son[1], (ilk,son)
    uygulamayi_kapat(c,bas,komut)
    return ilk,son


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma',type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak',type=Path,default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('--ariza',type=Path,default=Path('tests/drivers/ekran/dalga42_ariza.kem.in'))
    p.add_argument('--sure',type=int,default=1800)
    p.add_argument('--ornek',type=Path)
    p.add_argument('--olcum',type=Path,required=True)
    a=p.parse_args()
    if a.sure<1:
        p.error('Süre en az bir saniye olmalı')
    w=a.calisma.resolve()
    elf, ariza=w/'masaustu.elf',w/'ariza.elf'
    derle(a.derleyici,a.kaynak,elf)
    kaynak=w/'ariza.kem'
    kaynak.write_bytes(a.ariza.read_bytes())
    derle(a.derleyici,kaynak,ariza)
    usb,nvme,sata=imajlar(w,{x.name:x.read_bytes() for x in (elf,ariza)})
    with boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,proc,seri):
        c=SurecConsole(w,q,proc,seri)
        ilk,son=dene(c,elf,a.sure,a.olcum,a.ornek)
        c.shutdown()
    assert son[3:]==ilk[3:], ('kalıcı bellek büyüdü',ilk,son)
    print(f'DALGA42 SAĞLAMLIK OK {a.sure} saniye, kapanan pencere ve bellek {ilk} -> {son}',flush=True)


if __name__=='__main__':
    main()
