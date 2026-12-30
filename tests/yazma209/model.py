"""Python bayt modeli, her işlemden sonra EL0 okuması ve bağımsız son disk."""
from collections import Counter
from pathlib import Path
from random import Random
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
from arm_ramfb_kahin import kabuk_ac
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from surec_elf import derle
from surec_imaj import dosyali_fat


def uret(adet):
    r = Random(209)
    m = {}
    iz = bytearray()
    say = Counter()
    for _ in range(adet):
        x, y, b = (r.randrange(n) for n in (64,64,256))
        tur = r.choice([1,2,3,4,5,6]) if x in m else r.choice([0,0,0,5])
        if tur==4 and y in m:
            tur = 2
        a = m.get(x,b'')
        n = r.choice([1,15,511,512,513,1024,4096])
        ofs = r.randrange(min(8192,len(a)+100)+1)
        if tur==1 and len(a)+n>16384:
            tur = 6
        if tur==0:
            m[x] = bytes([b])*n
        elif tur==1:
            m[x] += bytes([b])*n
        elif tur==2:
            m[x] = a[:ofs].ljust(ofs,b'\0')+bytes([b])*n+a[ofs+n:]
        elif tur==3:
            del m[x]
        elif tur==4:
            m[y] = m.pop(x)
        elif tur==6:
            m[x] = b''
            n = 0
        son = m.get(y if tur==4 else x)
        h = 0
        for v in son or b'':
            h = (257*h+v)%2147483647
        iz.extend(struct.pack('<BBBBHHHIxx',tur,x,y,b,ofs,n,65535 if son is None else len(son),h))
        say[tur] += 1
    assert len(say)==7 and sum(say.values())==adet
    print('Model',adet,sorted(say.items()),flush=True)
    return iz, m


def kos(w,adet,imaj=Path('build/kem_os.img')):
    iz,m = uret(adet)
    w.mkdir(exist_ok=True)
    kaynak = w/'m.kem'
    shutil.copy(Path(__file__).with_name('model.kem.in'),kaynak)
    derle('build/codegen',kaynak,w/'m.elf',arm=True)
    dosyali_fat(w/'veri',{'bin':{'m.elf':(w/'m.elf').read_bytes(),'IZ':iz},'T':{}})
    v, = gpt(w/'d.img',[(w/'veri',0,DATA)])
    with kabuk_ac(w/'q',imaj,disk=v.disk,ek=('-no-reboot',)) as (c,q,_):
        b = c.komut(f'baslat m {adet}',sure=600 if adet>1000 else 30)
        kod = c.komut('sonuc')
        assert not b and kod==b'0\n',(b,kod)
    fs = Fat(v.read())
    assert set(fs.get('T'))=={'.','..'} | {f'F{x}' for x in m}
    for x,b in m.items():
        assert fs.get(f'T/F{x}')==b,x
    fs.verify_info()
    if shutil.which('fsck.fat'):
        (w/'son.fat').write_bytes(fs.data)
        subprocess.run(['fsck.fat','-n',w/'son.fat'],check=True)
    else:
        print('fsck.fat yok, bağımsız Dalga 12 okuyucusu kullanıldı')
    print('MODEL209 OK',adet,len(m),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build',prefix='m209-') as td:
        kos(Path(td).resolve(),20000)
