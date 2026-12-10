"""Pillow, RAMFB ve yerel UDP ile ARM medya/izleyici kâhini."""
from pathlib import Path
import sys
from traceback import print_exc

from ag_arm_derle import derle
from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, ethernet, ipv4, udp
from pcap_oku import cerceve_oku
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga33_arm_masaustu_kahin import git
from dalga34_izleme_kahin import say
from dalga34_resim_kahin import gifler, jpegler, model
from psf_kahin import screendump

TABLET=('-device','virtio-tablet-device')
MAC=bytes.fromhex('525400340015')


def medya(w,imaj):
    gif=gifler()
    jpeg=jpegler()
    dosyalar={**gif,**jpeg}
    dosyalar['kisa.gif']=gif['gecis.gif'][:1000]
    dosyalar['kisa.jpg']=jpeg['renk444.jpg'][:900]
    with kabuk_ac(w,imaj,True,dosyalar={'VERI':dosyalar}) as (c,q,_):
        for ad,veri in [*gif.items(),*jpeg.items()]:
            tur='GIF' if ad.endswith('.gif') else 'JPEG'
            (gen,yuk), beklenen=model(veri)
            c.yaz(f'goster /ev/VERI/{ad}\n'.encode())
            c.bekle((tur+' HAZIR Q cikis\n').encode())
            def oku():
                wpx,hpx,rgb=screendump(q.f,w/'resim.ppm',q.response)
                assert wpx>=gen and hpx>=yuk
                alan=b''.join(rgb[y*wpx*3:(y*wpx+gen)*3] for y in range(yuk))
                fark=[abs(a-b) for a,b in zip(alan,beklenen)]
                return max(fark),sum(fark)/len(fark)
            esik=4 if tur=='JPEG' else 0
            olcum=bekle(ad,oku,lambda o:o[0]<=esik and o[1]<=0.2,sure=12,surec=c.surec)
            print(f'ARM {ad} tepe={olcum[0]} ort={olcum[1]:.3f}',flush=True)
            c.yaz(b'q')
            assert c.bekle(ISTEM)==ISTEM
        c.komut('goster /ev/VERI/kisa.gif',b'HATA GIF bicimi\n')
        c.komut('goster /ev/VERI/kisa.jpg',b'HATA JPEG bicimi\n')
    with kabuk_ac(w.parent/'ekransiz',imaj,False,dosyalar={'VERI':dosyalar}) as (c,_,_):
        c.komut('goster /ev/VERI/gecis.gif',b'HATA ramfb yok\n')
        c.komut('baslat masaustu izleyici',b'HATA ramfb yok\n')


def grafik(w,imaj):
    with EthernetEs(dizin=w.parent) as es:
        net=('-netdev',es.qemu_netdev(),'-device','virtio-net-device,netdev=n0,mac=52:54:00:34:00:15')
        with kabuk_ac(w,imaj,True,ek=TABLET+net) as (c,q,_):
            c.komut('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
            c.komut('ag yanki',b'UDP yanki 9000\n')
            c.yaz(b'baslat masaustu izleyici\n')
            c.bekle(b'IZLEYICI HAZIR\n')
            ilk=bekle('ARM ilk grafik',lambda:say(w,q),lambda o:o and o[1]>5,sure=10,surec=c.surec)
            assert ilk[2]==0,ilk
            for i in range(80):
                yuk=bytes([i])*1200
                datagram=udp(ES_IP,KONUK_IP,40000,9000,yuk)
                es.gonder(ethernet(MAC,ES_MAC,2048,ipv4(ES_IP,KONUK_IP,17,datagram)))
                r=cerceve_oku(es.al(4))
                assert (r.protokol,r.kaynak_port,r.hedef_port,r.yuk[8:])==(17,9000,40000,yuk),r
            son=bekle('ARM ağ grafiği',lambda:say(w,q),lambda o:o and o[2]>10,sure=10,surec=c.surec)
            assert son[1]>5, son
            # Sanal tablet ayrı CPU yükü üretir. Başarı için her konum
            # değişikliği gerçek RAMFB dökümünde görülür.
            for x in range(530,610,2):
                git(q,x,335)
                def imlec():
                    gen,_,piksel=screendump(q.f,w/'imlec.ppm',q.response)
                    konum=3*(335*gen+x)
                    return piksel[konum:konum+3]==b'\xff'*3
                bekle('ARM tablet imleci',imlec,sure=3,surec=c.surec)
            yuk=bekle('ARM CPU grafiği',lambda:say(w,q),lambda o:o and o[0]>ilk[0],
                      sure=10,surec=c.surec)
            print(f'ARM izleyici CPU/bellek/ağ boşta={ilk}, UDP yükü={son}, tablet yükü={yuk}',flush=True)
            c.yaz(b'q')
            assert c.bekle(ISTEM)==ISTEM


if __name__=='__main__':
    hata=[]
    for ad in sys.argv[1:] or ['kemgu','codegen']:
        try:
            with calisma_dizini(prefix=f'a15-{ad[0]}-') as tmp:
                w=Path(tmp)
                imaj=derle(w/'cekirdek',Path('build')/ad,Path('build/kem_os_comb.kem'))
                medya(w/'medya',imaj)
                grafik(w/'grafik',imaj)
        except Exception as e:
            print_exc()
            hata.append((ad,str(e)))
    assert not hata,hata
