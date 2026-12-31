"""Gerçek durdurma deneyi. Dalga 49'un yazma ve boşaltma kancalarını kullanır."""
from dataclasses import replace
from pathlib import Path
from struct import pack_into, unpack_from
from tempfile import TemporaryDirectory
import subprocess
import sys

from dalga12_fat import Fat
from dalga12_imaj import gpt, DATA
from dalga49_arm_fs import ADIM, ISTEM, konuk, konuk_ac
from surec_imaj import dosyali_fat
from bekle import bekle


def hazirla(w, i):
    # Python: 65536//512 = 128. İki FAT sektörünü kapsayan iki zincir.
    eski = bytes([i])*65536
    yeni = bytes(range(256))*256
    p = w/'v'
    dosyali_fat(p, {'':{'P':b'p'*(512*i),'A':eski,'G':yeni}})
    fs = Fat(p.read_bytes())
    ilk = fs.directory(fs.root)['A'][0]
    bos, = unpack_from('<I',fs.data,512+492)
    # Dolu bir kümeyi ipucu olarak ver. İlk dosya ve komşular değişmemeli.
    with p.open('r+b') as f:
        for s in (1,7):
            f.seek(512*s+492)
            f.write((ilk+i%2).to_bytes(4,'little'))
    v, = gpt(w/'ilk.img', [(p,0,DATA)])
    return v, fs, ilk, bos, eski, yeni


def denetle(v, fs, ilk, bos, eski, yeni):
    # Her iki kopyadan erişilen zincir ve tahsis tablosunu ayrı doğrula.
    # Yalnız ilki, ikisi veya yalnız ikincisi ayrılmış olabilir.
    iki = bytearray(fs.fat)
    for k in range(bos,bos+128):
        pack_into('<I',iki,4*k,k+1 if k<bos+127 else 0xfffffff)
    son = bytearray(iki)
    son[ilk*4:(ilk+128)*4] = bytes(512)
    with v.disk.open('rb') as f:
        f.seek(v.start*512)
        b = f.read((fs.first+bos+128)*512)
    taban = fs.first*512
    n = len(iki)
    kok = fs.data[taban:taban+512]
    # Kaynakta P, A ve G kısa kayıtlarının önünde birer LFN var.
    of = kok.index(b'F0000002')
    c = unpack_from('<H',b,taban+of+26)[0]+65536*unpack_from('<H',b,taban+of+20)[0]
    assert c in (ilk,bos) and unpack_from('<I',b,taban+of+28)[0]==65536
    assert b[taban:taban+of]==kok[:of] and b[taban+of+32:taban+512]==kok[of+32:]
    for a in (taban-2*n,taban-n):
        fat = b[a:a+n]
        assert fat==iki or fat==(fs.fat if c==ilk else son), 'sahipsiz sınırı veya FAT'
        # Beklenen tablo her bağlantıyı ve son işaretini kapsar.
        yer = taban+(c-2)*512
        assert b[yer:yer+65536]==(eski if c==ilk else yeni)
    return c==bos


def dene(w, imaj, durum, nokta):
    v = durum[0]
    hedef = replace(v,disk=w/'deney.img')
    subprocess.run(['cp','--sparse=always','--reflink=auto',v.disk,hedef.disk],check=True)
    with konuk_ac(w,imaj,hedef.disk,'seri') as (c,q):
        c.bekle(ISTEM,sure=30)
        c.komut(f'd49kes {nokta}',b'')
        cmd = 'd49yaz /ev/G /ev/A'
        if nokta:
            c.yaz(cmd.encode()+b'\n')
            iz = bekle('D49 KES',lambda:c.seri.read_bytes()[c.konum:],
                       lambda s:f'D49 KES {nokta}\n'.encode() in s.replace(b'\r',b''),
                       sure=20,surec=c.surec)
        else:
            iz = c.komut(cmd,sure=20)
        # Dalga 49 gibi konuğa kapanış veya eşitleme yaptırma.
        q.call('quit')
        assert c.surec.wait(10)==0
    adimlar = ADIM.findall(iz)
    # Eşit boyda eski ilk küme tekrar ipucu olursa iki FSInfo zaten aynı.
    beklenen = 19 + 2*(durum[2]-9)%4
    assert len(adimlar)==(nokta or beklenen), (iz,adimlar)
    yeni = denetle(hedef,*durum[1:])
    assert yeni==(not nokta or nokta>=12), (nokta,yeni)
    return adimlar


def kos(w, imaj):
    toplam = 0
    for tur in range(1,27):
        durum = hazirla(w,tur)
        iz = dene(w,imaj,durum,0)
        for i in range(1,len(iz)+1):
            assert dene(w,imaj,durum,i)==iz[:i]
            toplam += 1
        print('KES209',tur,toplam,flush=True)
    assert toplam>=500


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build',prefix='kes209-') as td:
        w = Path(td).resolve()
        imaj = Path(sys.argv[1]) if len(sys.argv)>1 else konuk(w,'codegen',Path('build/kem_os_comb.kem'))
        kos(w,imaj)
