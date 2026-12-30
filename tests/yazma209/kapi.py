"""Konuğa kanca eklemeden QEMU blklogwrites ile 32 değişimin izini karşılaştır."""
from pathlib import Path
from struct import pack_into, unpack_from
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import qmp_baglan
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat
from olcum import hazirla, say
import model


def kayitlar(veri):
    # qemu-io driver=blklogwrites ile 1024 bayt yazma ve flush kaydı.
    imza,surum,n,boy = unpack_from('<QQQQ',veri)
    assert (imza,surum,boy)==(0x6a736677736872,1,512)
    i = 512
    for _ in range(n):
        lba,adet,bayrak,ek = unpack_from('<QQQQ',veri,i)
        assert not ek and ((adet==0 and bayrak==1) or (adet>0 and not bayrak))
        i += 512
        yield lba,veri[i:i+adet*512]
        i += adet*512
    assert i==len(veri)


def calistir(w,v,imaj,n):
    iz = w/'iz'
    iz.touch()
    seri = w/'seri'
    cmd = komut(['-display','none','-kernel',str(imaj),'-nic','none','-no-reboot',
                  '-monitor','none','-serial','stdio','-qmp',f'unix:{w}/qmp,server=on,wait=off',
                  '-global','virtio-mmio.force-legacy=false','-drive',
                  f'if=none,id=d0,driver=blklogwrites,file.driver=file,file.filename={v.disk},'
                  f'log.driver=file,log.filename={iz}','-device','virtio-blk-device,drive=d0'])
    with seri.open('wb') as f, qemu_ac(cmd,stdin=subprocess.PIPE,stdout=f) as p, \
            qmp_baglan(w/'qmp',p) as bag, bag.makefile('rwb',buffering=0) as s:
        c,q = ArmKabuk(seri,p),Qmp(s,s)
        c.bekle(ISTEM)
        ilk = say(q,'d0')
        assert not ilk['yazma']
        c.komut(f'baslat y rastgele /ev {n}',sure=30)
        kod = c.komut('sonuc')
        fark = say(q,'d0')-ilk
        q.call('quit')
        assert p.wait(10)==0
    assert kod==b'0\n', ('yazma',kod)
    log = list(kayitlar(iz.read_bytes()))
    assert sum(len(b)//512 for _,b in log)==fark['sektor']
    assert sum(bool(b) for _,b in log)==fark['yazma']
    assert fark['bosalt']==6*n, ('boşaltma',fark)
    return log[ilk['bosalt']:][:fark['yazma']+fark['bosalt']]


def dene(w, imaj, n=32):
    w.mkdir(exist_ok=True)
    eski = bytes([209])*65536
    dosyali_fat(w/'v',{'bin':hazirla(w,True),'':{'A':eski}})
    fs = Fat((w/'v').read_bytes())
    a = fs.directory(fs.root)['A'][0]
    b, = unpack_from('<I',fs.data,512+492)
    assert a+128==b and a%128
    # Dolu kümeye işaret eden FSInfo ayırma izni vermez.
    with (w/'v').open('r+b') as f:
        for i in (1,7):
            f.seek(512*i+492)
            f.write((a+1).to_bytes(4,'little'))
    v, = gpt(w/'d.img',[(w/'v',0,DATA)])
    log = calistir(w,v,imaj,n)
    ilk = fs.first
    boy = len(fs.fat)//512
    ana = ilk-2*boy
    tohum = 209
    i = 0

    def yaz(lba,adet=1,kural='sıra'):
        nonlocal i
        adr,parca = log[i]
        i += 1
        assert (adr-v.start,len(parca))==(lba,adet*512), (kural,i,adr-v.start,len(parca),lba,adet)
        return parca

    def bosalt():
        nonlocal i
        assert log[i]==(0,b''), ('boşaltma',i)
        i += 1

    for tur in range(n):
        for l in (6,0):
            assert yaz(l)[65]&1
        bosalt()
        tohum = tohum*48271%2147483647
        ofs = (tohum%16)*4096
        yeni = eski[:ofs]+bytes([tur])+bytes(range(256))[1:]+bytes(range(256))*15+eski[ofs+4096:]
        veri = b''.join(yaz(ilk+b-2+j,32) for j in range(0,128,32))
        assert veri==yeni, 'veri'
        bosalt()
        for k in (b,a):
            if k==a:
                d = yaz(ilk)
                o = d.index(b'F0000001A  ')
                assert unpack_from('<H',d,o+26)[0]==b and unpack_from('<I',d,o+28)[0]==len(yeni)
                bosalt()
            l = ana+k//128
            tablo = yaz(l,2)
            assert yaz(l+boy,2,'ikinci FAT')==tablo, 'ikinci FAT'
            zincir = unpack_from('<128I',tablo,4*(k%128))
            assert zincir==(tuple(range(k+1,k+128))+(0xfffffff,) if k==b else (0,)*128)
            if k==b:
                bosalt()
        for l in (1,7):
            assert unpack_from('<I',yaz(l),492)[0]==a, 'ipucu'
        bosalt()
        for l in (6,0):
            assert not yaz(l)[65]&1
        bosalt()
        a,b,eski = b,a,yeni
    assert i==len(log)
    son = Fat(v.read())
    assert son.get('A')==eski
    son.verify_info()
    print('YAZMA209 OK',n,'işlem',i,'adım',6*n,'boşaltma',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build',prefix='y209-') as td:
        w = Path(td).resolve()
        dene(w,Path('build/kem_os.img'))
        model.kos(w/'m',128)
    print('YAZMA209 süre',round(monotonic()-bas,2))
