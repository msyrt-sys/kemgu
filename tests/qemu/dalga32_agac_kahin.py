"""Zaman ölçümünde toplanmış ve yetim alt süreçleri kullanıcı CPU süresinde ayır."""
from pathlib import Path
import re
import struct
import sys

from bekle import bekle
from boru_kahin import BoruConsole
from dalga12_kahin import boot
from yuk170 import olcum_elfi
from surec_imaj import imajlar


def sure(c,komut):
    pid=c.sayi('kxs_pid_son')+1
    sonuc=[]
    def karsilastir(veri):
        m=re.fullmatch(fr'\[agacden.elf pid={pid} cikis=0\]\n'
                       r'ZAMAN GERCEK_US (\d+) KULLANICI_US (\d+)\n',veri.decode())
        assert m,veri
        sonuc.extend(map(int,m.groups()))
    c.run(komut,karsilastir)
    c.run('echo $?',b'0\n')
    return tuple(sonuc)


def yetim_durumu(c, pid, canli):
    # D-1128. Kabuğun kendi çocuğundan farklı olarak öksüz, havuzu
    # döndüğünde toplanır. Çıkış kodunu bekle ile ikinci kez alamayız.
    def oku():
        ham = c.mem(c.symbols['kdl_dilim_tablo'], 8*272)
        return [(i, r[20]) for i, r in enumerate(struct.iter_unpack('<34Q', ham))
                if r[21] == pid]

    if canli:
        (i, durum), = oku()
        assert durum in (1, 2, 5) and c.sayi('kxs_yetim') & (1 << i), (i, durum)
    else:
        bekle(f'Yetim {pid} toplandı', oku, lambda kayit: not kayit, surec=c.p)
        assert c.sayi('kxs_yetim') == 0
        c.run(f'bekle {pid}', b'HATA pid bulunamadi\n')


def kos(w):
    # Ara süreç beklemeden döner. Kök, yetimin ve canlı dalın ilk
    # hesabını tamamladığını ayrı RAM dosyalarından öğrenir.
    yardim = """
işlev dal_bildir(ad: metin) -> tam64 {
    değişken fd: tam64=sis_ac(ad,7);
    eğer fd<3 { ver 20; }
    ver sis_kapat(fd);
}
işlev dal_bekle(ad: metin) -> tam64 {
    iken doğru {
        değişken fd: tam64=sis_ac(ad,0);
        eğer fd>=3 { ver sis_kapat(fd); }
        eğer fd!= -2 veya sis_uyu(10)!=0 { ver 21; }
    }
    ver 22;
}
"""
    dal = """    eğer kag_esit(kip,"yetim-son") {
        eğer agacden_yaprak()!=0 { ver 23; }
        ver dal_bildir("/ram/yetim");
    }
"""
    isaret = '    eğer kag_esit(kip,"yetim")'
    veri = olcum_elfi(w, 'agacden', [
        ('işlev kullanici_main', yardim+'işlev kullanici_main'),
        ('agacden_baslat(yol,"yaprak",yanlış)', 'agacden_baslat(yol,"yetim-son",yanlış)'),
        (isaret, dal+isaret),
        ('ver sis_uyu(1500);', 'ver dal_bekle("/ram/yetim");'),
        ('ver sis_uyu(1200);', 'ver dal_bekle("/ram/canli");'),
        ('eğer sis_uyu(8000)!=0 { ver 9; }', """eğer dal_bildir("/ram/canli")!=0 { ver 9; }
        iken doğru { eğer sis_uyu(1000)!=0 { ver 9; } }"""),
    ])
    usb,nvme,sata=imajlar(w,{'agacden.elf':veri})
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        _,yaprak=sure(c,'zaman agacden yaprak')
        assert yaprak>100000,yaprak
        duvar,agac=sure(c,'zaman agacden')
        assert 1.7*yaprak<=agac<=2.3*yaprak and agac<=duvar,(yaprak,agac,duvar)

        # Kökün beklediği ara süreç biter. Torun yeni ebeveyniyle de aynı ağaca aittir.
        bos = c.bos_cerceve()
        _,yetim=sure(c,'zaman agacden yetim')
        pid=c.sayi('kxs_pid_son')
        yetim_durumu(c, pid, False)
        assert c.bos_cerceve() == bos
        assert .8*yaprak<=yetim<=1.2*yaprak,(yaprak,yetim)

        # İkinci dalı gören ilk ölçümün son anında alt süreç hâlâ uyuyordur.
        _,canli=sure(c,'zaman agacden canli')
        pid=c.sayi('kxs_pid_son')
        yetim_durumu(c, pid, True)
        assert c.bos_cerceve() < bos
        c.run(f'oldur -SONLANDIR {pid}')
        yetim_durumu(c, pid, False)
        assert c.bos_cerceve() == bos
        assert .8*yaprak<=canli<=1.2*yaprak,(yaprak,canli)

        pid=c.sayi('kxs_pid_son')+1
        c.run('agacden iki-parca &',f'pid={pid}\n'.encode())
        def kabuk(veri):
            assert re.fullmatch(rb'eski\nZAMAN GERCEK_US \d+ KULLANICI_US 0\n',veri),veri
        c.run('zaman echo eski',kabuk)
        _,son=sure(c,'zaman agacden yaprak')
        assert .8*yaprak<=son<=1.2*yaprak,(yaprak,son)
        c.run(f'oldur -SONLANDIR {pid}')
        c.run(f'bekle {pid}',f'[agacden.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
        c.shutdown()
    print(f'ZAMAN AĞAÇ OK yaprak {yaprak} µs, ağaç {agac} µs, yetim {yetim} µs, canlı {canli} µs',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
