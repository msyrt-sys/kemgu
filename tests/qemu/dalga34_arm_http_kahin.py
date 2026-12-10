"""ARM yerel HTTP isteği, gzip, aralık ve FAT32 kâhini."""
import gzip
import http.client
import random
import re
import subprocess
from contextlib import closing
from pathlib import Path
import sys
from traceback import print_exc

from ag_arm_derle import derle
from ag_http_kahin import ARALIK_VERI, GZIP_VERI as X86_VERI, YARIM, http_es
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini

GZIP_VERI = X86_VERI[:49153]
NET = ('-netdev','user,id=n0,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
       '-device','virtio-net-device,netdev=n0')


def kos(w,imaj):
    yol = w/'http'
    sikismayan=random.Random(34).randbytes(65536)
    dosyalar={'VERI':{'gzip.txt': GZIP_VERI, 'sikismayan.bin':sikismayan, 'DEVAM.BIN':YARIM, 'YANLIS.BIN':YARIM}}
    with http_es(gzip_govde=gzip.compress(GZIP_VERI,mtime=0)) as (port, kayit):
        with kabuk_ac(yol,imaj,dosyalar=dosyalar,ek=NET) as (c,q,_):
            url=f'http://10.0.2.2:{port}'
            c.komut(f'indir {url}/gzip /ev/VERI/GZIP.BIN',f'indir tamam {len(GZIP_VERI)}\n'.encode())
            c.komut(f'indir {url}/gzip-parca /ev/VERI/PARCA.BIN',f'indir tamam {len(GZIP_VERI)}\n'.encode())
            r=c.komut(f'indir {url}/gzip-bozuk /ev/VERI/BOZUK.BIN')
            assert b'HATA ' in r, r
            c.komut(f'indir --devam {url}/devam /ev/VERI/DEVAM.BIN',f'indir tamam {len(ARALIK_VERI)}\n'.encode())
            c.komut(f'indir --devam {url}/devam /ev/VERI/DEVAM.BIN',f'indir tamam {len(ARALIK_VERI)}\n'.encode())
            c.komut(f'indir --devam {url}/devam-yanlis /ev/VERI/YANLIS.BIN',b'HATA indir gecersiz aralik\n')
            yon=q.call('human-monitor-command',{'command-line':'info usernet'})
            yerel=int(re.search(r'127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080',yon)[1])
            c.yaz(b'sunucu http /ev/VERI\n')
            c.bekle(b'HTTP dinliyor 8080\n')
            run=subprocess.run(['curl','--noproxy','*','-fsS','--compressed','--max-time','12',
                                '-D',str(w/'baslik'),f'http://127.0.0.1:{yerel}/gzip.txt'],
                               capture_output=True,check=True)
            assert run.stdout==GZIP_VERI
            assert b'content-encoding: gzip\r\n' in (w/'baslik').read_bytes().lower()
            with closing(http.client.HTTPConnection('127.0.0.1',yerel,timeout=12)) as h:
                h.request('GET','/gzip.txt',headers={'Accept-Encoding':'gzip;q=0, *;q=1'})
                r=h.getresponse()
                assert r.status==200 and not r.getheader('Content-Encoding') and r.read()==GZIP_VERI
                h.request('GET','/sikismayan.bin',headers={'Accept-Encoding':'gzip'})
                r=h.getresponse()
                assert r.status==200 and not r.getheader('Content-Encoding') and r.read()==sikismayan
                h.request('GET','/gzip.txt',headers={'Range':'bytes=10-24','Accept-Encoding':'gzip'})
                r=h.getresponse()
                assert r.status==206 and r.getheader('Content-Range')==f'bytes 10-24/{len(GZIP_VERI)}'
                assert not r.getheader('Content-Encoding') and r.read()==GZIP_VERI[10:25]
                h.request('GET','/gzip.txt',headers={'Range':'bytes=999999-'})
                r=h.getresponse()
                assert r.status==416 and r.getheader('Content-Range')==f'bytes */{len(GZIP_VERI)}'
                assert r.read()==b''
            c.yaz(b'\x03')
            assert c.bekle(ISTEM)==ISTEM
            c.komut('sync',b'')
            q.call('quit')
    assert [a for a,*_ in kayit]==['/gzip','/gzip-parca','/gzip-bozuk','/devam','/devam','/devam-yanlis']
    disk=yol/'disk.img'
    fat=host_fat(disk,host_liste(disk)[1][1])
    assert fat.get('/VERI/GZIP.BIN')==GZIP_VERI and fat.get('/VERI/PARCA.BIN')==GZIP_VERI
    assert fat.get('/VERI/DEVAM.BIN')==ARALIK_VERI and fat.get('/VERI/YANLIS.BIN')==YARIM
    assert 'BOZUK.BIN' not in fat.get('/VERI')
    print('ARM HTTP gzip/chunked, CRC, resume, 206/416 ve curl doğrulandı',flush=True)


if __name__=='__main__':
    derleyiciler=sys.argv[1:] or ['kemgu','codegen']
    hata=[]
    for ad in derleyiciler:
        try:
            with calisma_dizini(prefix=f'a14-{ad[0]}-') as tmp:
                w=Path(tmp)
                kos(w,derle(w/'cekirdek',Path('build')/ad,Path('build/kem_os_comb.kem')))
        except Exception as e:
            print_exc()
            hata.append((ad,str(e)))
    assert not hata,hata
