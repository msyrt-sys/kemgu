"""ARM seri kabuk paritesini gerçek KVM konuğu ve bağımsız FAT/host araçlarıyla ölç."""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess

from ag_arm_derle import derle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Qmp
from qemu_arm import hizlandirici, komut, qemu_ac
from smp_kahin import bellek, semboller
from surec_imaj import dosyali_fat


ISTEM = b'kemgu> '
METIN = 'zeytin\nağaç\narmut\nağaç\nağaç\n'.encode()
ESKI = 'bir\nikinci\nson\n'.encode()
YENI = 'bir\ndeğişti\nson\n'.encode()


class ArmKabuk:
    def __init__(self, seri, surec):
        self.seri = seri
        self.surec = surec
        self.konum = 0

    def bekle(self, son, *, sure=12):
        b = bekle(repr(son), lambda: self.seri.read_bytes()[self.konum:],
                  lambda x: x.endswith(son), sure=sure, surec=self.surec,
                  ilerleme=len, bildirim=self.seri, tavan=sure if sure > 60 else None)
        self.konum += len(b)
        return b.replace(b'\r\n', b'\n')

    def yaz(self, metin):
        self.surec.stdin.write(metin)
        self.surec.stdin.flush()

    def komut(self, metin, cikti=None, *, sure=12):
        satir = metin.encode()
        self.yaz(satir+b'\n')
        b = self.bekle(ISTEM,sure=sure)
        assert b.startswith(satir+b'\n'), (metin, b)
        b = b[len(satir)+1:-len(ISTEM)]
        assert cikti is None or b==cikti, (metin, b, cikti)
        return b


def dil(c):
    c.komut('ortam', b'KONU=ARM\n')
    c.komut('echo $KONU', b'ARM\n')
    c.komut('calistir -e GIRDI/AKIS.KS iki uc', b'2:iki:uc:\nolmadi\nbir\niki\n1:uc\n2:iki\n')
    c.komut('calistir -e GIRDI/DONGU.KS', b'bir\niki\ndosya\n')
    c.komut('calistir -e GIRDI/EKSIK.KS', b'HATA betik satir 2: betik son eksik\n')
    c.komut('calistir -e GIRDI/SONSUZ.KS', b'HATA betik satir 1: betik adim siniri\n')
    c.komut('mkdir JOKER', b'')
    c.komut('yaz JOKER/b.txt ikinci', b'')
    c.komut('yaz JOKER/a.txt ilk', b'')
    c.komut('echo JOKER/*.txt', b'JOKER/a.txt JOKER/b.txt\n')
    c.komut('cat JOKER/*.txt', b'ilk\nikinci\n')
    c.komut('echo JOKER/yok*.txt', b'JOKER/yok*.txt\n')
    c.komut('echo JOKER/*.txt | wc -w', b'2\n')
    c.komut('echo ilk > YON.TXT', b'')
    c.komut('echo son >> YON.TXT', b'')
    c.komut('cat < YON.TXT | kedi | cat', b'ilk\nson\n')
    c.komut('echo baska > YON.TXT', b'')
    c.komut('cat YON.TXT', b'baska\n')
    assert b'HATA ' in c.komut('cat < YOK.TXT')
    c.komut('echo $?', b'1\n')
    c.komut('echo yok > /diskler/virtio0p1/ESP.TXT', b'HATA ESP salt okunur\n')
    c.komut('echo x | olmayan | cat > HATA.TXT', b'HATA boru komutu bilinmiyor\n')
    c.komut('calistir -e GIRDI/BETIK.KS', b'betik\nHATA betik satir 3: bulunamadi\n')
    c.komut('echo $?', b'1\n')
    c.komut('calistir GIRDI/BETIK.KS', b'betik\nHATA betik satir 3: bulunamadi\nbitis\n')
    c.komut('echo $?', b'0\n')


def arac(c,w):
    ornekler=(
        ('wc -w < GIRDI/UTF.TXT > WC.OUT', ['wc','-w'], METIN),
        ('head -n 2 < GIRDI/UTF.TXT > HEAD.OUT', ['head','-n','2'], METIN),
        ('tail -n 2 < GIRDI/UTF.TXT > TAIL.OUT', ['tail','-n','2'], METIN),
        ('cat GIRDI/UTF.TXT | sort > SORT.OUT', ['sort'], METIN),
        ('cat GIRDI/UTF.TXT | uniq > UNIQ.OUT', ['uniq'], METIN),
        ('grep ^ağaç$ < GIRDI/UTF.TXT > GREP.OUT', ['grep','^ağaç$'], METIN),
    )
    beklenen={}
    for satir, argv, veri in ornekler:
        c.komut(satir,b'')
        beklenen[satir.rsplit(' ',1)[1]]=subprocess.check_output(argv,input=veri,env={**os.environ,'LC_ALL':'C'})
    c.komut('grep bulamaz < GIRDI/UTF.TXT > BOS.OUT',b'')
    c.komut('echo $?',b'1\n')
    assert b'HATA ' in c.komut('grep [ < GIRDI/UTF.TXT')
    c.komut('echo $?',b'2\n')
    c.komut('diff GIRDI/ESKI.TXT GIRDI/YENI.TXT > DIFF.OUT',b'')
    c.komut('echo $?',b'1\n')
    once,sonra=w/'eski.host',w/'yeni.host'
    once.write_bytes(ESKI)
    sonra.write_bytes(YENI)
    diff=subprocess.run(['diff',once,sonra],capture_output=True,env={**os.environ,'LC_ALL':'C'})
    assert diff.returncode==1
    beklenen['DIFF.OUT']=diff.stdout
    beklenen['BOS.OUT']=b''
    return beklenen


def dizin(c):
    c.komut('mkdir DIR',b'')
    c.komut('mkdir DIR/ALT',b'')
    c.komut('yaz DIR/ALT/ILK.TXT veri',b'')
    c.komut('cp -r DIR KOPYA',b'')
    c.komut('find /KOPYA -name *.TXT',b'/KOPYA/ALT/ILK.TXT\n')
    assert re.fullmatch(rb'\d+\t/KOPYA\n',c.komut('du /KOPYA'))
    df=re.fullmatch(rb'DF /diskler/virtio0p2 (\d+) (\d+) (\d+) (\d+)\n',c.komut('df /KOPYA'))
    assert df, 'df çıktısı'
    toplam,kullanilan,bos,birim=map(int,df.groups())
    assert toplam==kullanilan+bos and min(kullanilan,bos,birim)>0
    assert b'HATA ' in c.komut('cp -r DIR DIR/IC')
    c.komut('rm -r /',b'HATA kok silinemez\n')
    c.komut('rm -r /diskler/virtio0p1',b'HATA kok silinemez\n')
    c.komut('rm -r KOPYA',b'')
    assert b'HATA ' in c.komut('cat KOPYA/ALT/ILK.TXT')


def duzenle(c):
    c.yaz(b'duzenle GIRDI/ESKI.TXT\n')
    c.bekle(b'Ctrl+Q cik\n')
    c.yaz(b'\x06')
    c.bekle(b'DUZENLE ARA\n')
    c.yaz(b'ikinci\n')
    c.bekle(b'DUZENLE SATIR 2\n')
    c.yaz(b'\x12')
    c.bekle(b'DUZENLE ARA\n')
    c.yaz(b'bir\n')
    c.bekle(b'DUZENLE SATIR 1\n')
    c.yaz(b'\x07')
    c.bekle(b'DUZENLE GIT\n')
    c.yaz(b'2\n')
    c.bekle(b'DUZENLE SATIR 2\n')
    c.yaz(b'X\x1a')
    c.bekle(b'DUZENLE GERI ALINDI\n')
    c.yaz('Y\x13'.encode())
    c.bekle(b'DUZENLE KAYDEDILDI\n')
    c.yaz(b'Z\x11')
    c.bekle(b'DUZENLE KAYDEDILMEDI\n')
    c.yaz(b'\x11')
    c.bekle(ISTEM)

    c.yaz(b'duzenle GIRDI/UTF.TXT\n')
    c.bekle(b'Ctrl+Q cik\n')
    c.yaz(b'\x16')
    c.bekle(b'DUZENLE YAPISTIRILAMADI\n')
    c.yaz(b'\x07')
    c.bekle(b'DUZENLE GIT\n')
    c.yaz(b'2\n')
    c.bekle(b'DUZENLE SATIR 2\n')
    c.yaz(b'\x03\x0f')
    assert b'DUZENLE KOPYALANDI\n' in c.bekle(b'DUZENLE AC\n')
    c.yaz(b'GIRDI/PANO.TXT\n')
    c.bekle(b'DUZENLE BELGE GIRDI/PANO.TXT\n')
    c.yaz(b'\x16\x1a')
    assert b'DUZENLE YAPISTIRILDI\n' in c.bekle(b'DUZENLE GERI ALINDI\n')
    c.yaz(b'\x19\x09')
    assert b'DUZENLE YINELENDI\n' in c.bekle(b'DUZENLE HARFE DUYARSIZ\n')
    c.yaz(b'\x17')
    c.bekle(b'DUZENLE DEGISTIR\n')
    c.yaz('AĞAÇ\n'.encode())
    c.bekle(b'DUZENLE YERINE\n')
    c.yaz('İş\n'.encode())
    c.bekle(b'DUZENLE 1 TEK 2 TUMU\n')
    c.yaz(b'2\n')
    c.bekle(b'DUZENLE DEGISEN 1\n')
    # Sığmayan metin boş sayılsaydı eşleşen her yer silinirdi. Backspace çok baytlı harfi bütün siler.
    c.yaz('\x17İş\n'.encode()+b'k'*257+b'\n')
    assert b'DUZENLE DEGISEN' not in c.bekle(b'DUZENLE METIN UZUN\n')
    c.yaz('\x06İşç\x7f\n'.encode())
    assert b'DUZENLE BULUNAMADI' not in c.bekle(b'DUZENLE SATIR ')
    c.yaz(b'\x13')
    c.bekle(b'DUZENLE KAYDEDILDI\n')
    c.yaz(b'\x14')
    c.bekle(b'DUZENLE BELGE GIRDI/UTF.TXT\n')
    c.yaz(b'\x11')
    c.bekle(ISTEM)


def is_kos(c):
    c.komut('echo arka &',b'IS %1\n')
    sonuc=c.komut('isler')
    assert sonuc.startswith(b'%1 ') and b'echo arka' in sonuc, sonuc
    c.komut('echo canli',b'canli\n')
    c.komut('onplan %1',b'arka\n')
    c.komut('onplan %1',b'HATA is bulunamadi\n')
    c.komut('calistir GIRDI/UZUN.KS &',b'IS %2\n')
    for _ in range(12):
        if c.komut('cat BASLADI.TXT')==b'evet\n':
            break
    else:
        raise AssertionError('Arka plan betiği ilk satırı çalıştırmadı')
    c.komut('sonlandir %2',b'')
    assert b'%2 sonlandirildi ' in c.komut('isler')
    b=c.komut('onplan %2')
    assert not b.replace(METIN,b''), b
    c.komut('echo $?',b'130\n')
    c.komut('calistir -e GIRDI/ALT.KS arka &', b'IS %3\n')
    c.komut('onplan %3', b'1:arka\n')


def yigin_payi(w, p, soket, imaj):
    """Ana yığının dokunulmamış alt kısmı: QEMU belleği sıfırla başlar. [D-1137] 16 KB'lık yığın .bss'e taşıyordu."""
    sim = semboller(imaj.with_suffix('.elf'))
    alt, ust = sim['__stack_alt'], sim['__stack_top']
    with qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as f:
        ham = bellek(Qmp(f, f), w, alt, ust-alt)
    kullanilan = len(ham.lstrip(b'\0'))
    assert 0 < kullanilan <= (ust-alt)*3//4, ('ana yığın payı', kullanilan, ust-alt)
    return f'{kullanilan}/{ust-alt}'


def kos(w,imaj,*,hiz=None):
    w.mkdir(exist_ok=True,parents=True)
    esp=w/'esp.fat'
    data=w/'veri.fat'
    disk=w/'disk.img'
    dosyali_fat(esp,{})
    dosyali_fat(data,{'':{'.kabukrc': b'# ARM\nayarla KONU=ARM\necho ARM-RC\n'},
                      'GIRDI':{'BETIK.KS': b'# yorum\necho betik\ncat YOK.TXT\necho bitis\n',
                               'UZUN.KS': b'yaz BASLADI.TXT evet\n'+b'cat GIRDI/UTF.TXT\n'*2000+b'yaz BITTI.TXT hayir\n',
                               'AKIS.KS': (
                                   'echo $#:$1:$2:$3\n'
                                   'eğer cd /bulunmaz\necho hatali\ndeğilse\necho olmadi\nson\n'
                                   'ayarla HEDEF=/\niken cd $HEDEF\n'
                                   '  eğer cd /ev\n    echo bir\n  son\n'
                                   '  echo $1\n  ayarla HEDEF=/bulunmaz\nson\n'
                                   'cd /\ncalistir -e GIRDI/ALT.KS $2\necho $#:$1\n'
                               ).encode(),
                               'DONGU.KS': ('için x içinde bir iki { echo $x }\n'
                                            'eğer koşul -f GIRDI/UTF.TXT\necho dosya\nson\n').encode(),
                               'ALT.KS': b'echo $#:$1\n',
                               'EKSIK.KS': 'echo yan_etki\neğer cd /\n'.encode(),
                               'SONSUZ.KS': b'iken ayarla SABIT=1\nson\n',
                               'UTF.TXT':METIN,'ESKI.TXT':ESKI,'YENI.TXT':YENI}})
    gpt(disk,[(esp,0,ESP),(data,0,DATA)])
    (_,lba_esp,uzun),(_,lba,_)=host_liste(disk)
    seri=w/'seri'
    soket=Path(os.path.relpath(w/'qmp'))
    cmd=komut(['-netdev','user,id=parite,restrict=on',
               '-device','virtio-net-device,netdev=parite,mac=52:54:00:25:00:01',
               '-display','none','-kernel',str(imaj),
               '-global','virtio-mmio.force-legacy=false',
               '-drive',f'file={disk},format=raw,if=none,id=d0','-device','virtio-blk-device,drive=d0',
               '-serial','stdio','-monitor','none','-qmp',f'unix:{soket},server=on,wait=off'],hiz=hiz)
    with seri.open('wb') as f, qemu_ac(cmd,stdin=subprocess.PIPE,stdout=f) as p:
        c=ArmKabuk(seri,p)
        assert b'ARM-RC\n' in c.bekle(ISTEM)
        c.komut('ag arayuzler', b'virtio-net-mmio MAC 52:54:00:25:00:01\n')
        dil(c)
        beklenen=arac(c,w)
        dizin(c)
        duzenle(c)
        is_kos(c)
        c.komut('yaz çalışma_günlüğü.txt Merhaba',b'')
        c.komut('cat çalışma_günlüğü.txt',b'Merhaba\n')
        yigin=yigin_payi(w,p,soket,imaj)
    with disk.open('rb') as f:
        f.seek(lba_esp*512)
        assert sha256(f.read(uzun*512)).digest()==sha256(esp.read_bytes()).digest(), 'ESP yazıldı'
    fat=host_fat(disk,lba)
    beklenen.update({'GIRDI/PANO.TXT':'İş\n'.encode(),'GIRDI/ESKI.TXT':b'bir\nYikinci\nson\n','YON.TXT':b'baska\n','çalışma_günlüğü.txt':b'Merhaba'})
    for ad, veri in beklenen.items():
        assert fat.get(ad)==veri,(ad,fat.get(ad),veri)
    for ad in ('HATA.TXT','KOPYA','BITTI.TXT'):
        assert ad not in fat.directory(fat.root), ad
    fat.verify_info()
    data.write_bytes(fat.data)
    subprocess.run(['fsck.fat','-n',data],check=True)
    print(f'ARM {hizlandirici(hiz)}: yönlendirme, ortam/betik, yedi araç, dosya ağacı, düzenleme, işler, LFN ve salt okunur ESP geçti (ana yığın {yigin})')


def takim(imaj):
    with calisma_dizini(prefix='arm-parite-') as td:
        w=Path(td)
        self_imaj=derle(w/'self-img',Path('build/codegen'),Path('build/kem_os_comb.kem'))
        kos(w/'c',imaj)
        kos(w/'self',self_imaj)


if __name__=='__main__':
    takim(Path('build/kem_os.img').resolve())
