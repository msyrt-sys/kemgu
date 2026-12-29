"""ARM64 RAMFB ve virtio tablet ile masaüstü oturumunu sına."""
import gorunum139
import argparse
from pathlib import Path
import ramfb_eski

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from masa_ozet import arm_hazir, ozetler
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga33_arm_masaustu_kahin import dugme, git, TABLET
from dalga33_pencere_kahin import kare, yazi
from psf_kahin import screendump


def kare_beklenen(ps, odak, fare, dugmeler):
    gen, yuk = 640,376
    # RAMFB oturumu arka plan gradyanını üretir, simgeler bu kipte yüklenmez.
    arka = tuple((bytes((16,30+y//24,48+y//24)),) for y in range(yuk))
    beklenen=bytearray(kare(ps,odak,fare,{p[0]: [] for p in ps},gen=gen,yuk=yuk,denetimler=True,resim=arka,
                            basliklar={1:'1',2:'2'}))
    beklenen.extend(b'\x72\x83\x9a'*gen)
    beklenen.extend(b'\x22\x32\x49'*(gen*23))

    def satir(x,y,n,renk):
        bas=3*(gen*y+x)
        beklenen[bas:bas+n*3]=renk*n

    for i in dugmeler:
        x=8+128*(abs(i)-1)
        renk=gorunum139.PNC_ODAK if i==odak else (0x29374a if i<0 else gorunum139.PASIF)
        for y in range(380,400):
            satir(x,y,112,renk.to_bytes(3,'big'))
        yazi(satir,x+8,380,str(abs(i)))
    return beklenen


def kos(w,imaj,ornek):
    with kabuk_ac(w/'masa',imaj,True,ek=TABLET) as (c,q,_):
        yol=w/'arm-masaustu.ppm'
        c.yaz(b'baslat masaustu oturum\n')
        hazir, alanlar = arm_hazir(c)
        assert hazir == b'MASAUSTU HAZIR 640x400', hazir
        a,b=(1,64,64),(2,192,128)
        # İlk görüntüyü yeniden denemeden, aynı RGB kuralıyla karşılaştır.
        gen, yuk, piksel = screendump(q.f, yol, q.response)
        assert (gen, yuk) == (640, 400)
        hedef = kare_beklenen((a,b), 2, (0,0), (1,2))
        assert alanlar == ozetler(piksel, gen, yuk, b) == ozetler(hedef, gen, yuk, b)
        print('H6 ARM dört RAMFB bölgesi OK', flush=True)

        def olc(ps,odak,fare,dugmeler,ad):
            hedef=kare_beklenen(ps,odak,fare,dugmeler)

            def oku():
                gen,yuk,piksel=screendump(q.f,yol,q.response)
                assert (gen,yuk)==(640,400)
                if piksel==hedef:
                    return 'tamam'
                return next((i//3%640,i//3//640,piksel[i],hedef[i])
                            for i in range(len(hedef)) if piksel[i]!=hedef[i])

            bekle(ad,oku,lambda v:v=='tamam',sure=10,surec=c.surec)

        def tik():
            dugme(q,True)
            dugme(q,False)

        olc((a,b),2,(0,0),(1,2),'RAMFB iki pencere ve görev çubuğu')
        git(q,110,74)
        dugme(q,True)
        olc((b,a),1,(110,74),(1,2),'virtio tablet odağı')
        git(q,140,94)
        a=(1,94,84)
        olc((b,a),1,(140,94),(1,2),'virtio tablet sürükleme')
        dugme(q,False)
        git(q,95,150)
        dugme(q,True)
        git(q,75,150)
        a=(1,74,84,292,160)
        olc((b,a),1,(75,150),(1,2),'sol kenardan boyutlandırma')
        dugme(q,False)
        git(q,145,95)
        tik()
        tik()
        olc((b,(1,0,0,640,376)),1,(145,95),(1,2),'başlığa çift tıklama ve büyütme')
        if ornek:
            ornek.write_bytes(yol.read_bytes())
        # Büyümüş pencerenin başlığında aynı iki tıklama önceki çerçeveyi geri getirir.
        git(q,144,12)
        tik()
        tik()
        olc((b,a),1,(144,12),(1,2),'önceki boyuta dönüş')
        git(q,334,96)
        tik()
        olc((b,),2,(334,96),(-1,2),'birinci pencere küçültüldü')
        git(q,50,390)
        tik()
        olc((b,a),1,(50,375),(1,2),'görev çubuğundan geri açıldı')
        git(q,354,96)
        tik()
        olc((b,),2,(354,96),(2,),'birinci pencere kapatıldı')
        c.yaz(b'q')
        assert c.bekle(ISTEM)==ISTEM
    print('DALGA42 ARM OK RAMFB, tablet, odak, kenar, çift tıklama, küçültme ve kapanış',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma',type=Path)
    p.add_argument('derleyici',type=Path)
    p.add_argument('--kaynak',type=Path,default=Path('build/kem_os_comb.kem'))
    p.add_argument('--ornek',type=Path)
    a=p.parse_args()
    w=a.calisma.resolve()
    kos(w,derle(w/'cekirdek',a.derleyici,ramfb_eski.yaz(w, a.kaynak)),a.ornek)


if __name__=='__main__':
    main()
