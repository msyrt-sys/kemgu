"""GOP pikselini ve CPU'nun gerçek #UD çerçevesini bağımsız QMP ile doğrula."""
from pathlib import Path
import re
import sys

from ag_iki_konuk import hazir
from dalga12_kahin import Console,boot,wait_for
from gop_konsol_kahin import kos as konsol_kos
from surec_imaj import imajlar


def kare(q,w):
    pp=w/'erken.ppm'
    q.call('screendump',{'filename':str(pp)})
    b=pp.read_bytes()
    m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s',b)
    assert m is not None
    return int(m[1]),b[m.end():]


def kos(kok):
    for adim in (1,2,3,4,0):
        w=hazir(kok,'t'+str(adim))
        ayar=b'tani=1\r\n'
        if adim:ayar+=f'tani_istisna={adim}\n'.encode()
        usb,nvme,sata=imajlar(w,{},ayar=ayar)
        with boot(w,usb[0],nvme,sata) as (q,p,ser):
            def oku():return ser.read_bytes() if ser.exists() else b''
            if adim:
                try:
                    wait_for(p,lambda:re.search(rb'^ADIM [0-9A-F]{16}',oku(),re.M),20,bildirim=ser)
                except AssertionError:
                    if p.poll() is None:
                        _, piksel = kare(q,w)
                        sayi = piksel.count(bytes.fromhex('402040'))
                        print(f'ERKEN_EKRAN_HATA adım={adim} hata_renkli_piksel={sayi} '
                              f'QMP={q.call("query-status")} seri={oku()[-240:]!r}', flush=True)
                    raise
                kayit=oku()
                for ad in ('VEKTOR','HATA','RIP','CR2','ADIM'):
                    assert re.search(rb'^'+ad.encode()+rb' [0-9A-F]{16}',kayit,re.M)
                assert f'ADIM {adim:016X}'.encode() in kayit and b'VEKTOR 0000000000000006' in kayit
                gen,b=kare(q,w)
                # Altı satırda hem yazı hem arka plan: tek renkli hata ekranı geçemez.
                for i in range(6):
                    satir=b[i*32*gen*3:(i+1)*32*gen*3]
                    assert satir.count(bytes.fromhex('402040'))>100 and satir.count(b'\xff\xff\xff')>5,i
            else:
                wait_for(p,lambda:b'TANI ACILIS' in oku(),20,bildirim=ser)
                gen,b=kare(q,w)
                assert b.count(bytes.fromhex('182818'))>100
                c=Console(w,q,p,ser);c.shutdown()
        print('ERKEN_GOP',adim,'GOP renkleri ve seri kayıt geçti',flush=True)
    konsol_kos(kok)


if __name__=='__main__':kos(Path(sys.argv[1]).resolve())
