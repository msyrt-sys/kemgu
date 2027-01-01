"""PS/2 halkasının kendi kaynağını konakta koşar: taşma ve hatalı bayt fare paketini kaydırmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
KAYNAK = Path(os.environ.get('HALKA365_KAYNAK', KOK/'runtime/mimari/x86_64/kem_ps2_hw.kem'))
ANA = '''kullan drivers::ps2::fare::{ FareDurumu, fare_yeni, fare_bayt };
çıplak işlev halka_ayir(n: tam64) -> tam64 { değişken s: metin=bellek_al(n); değişken p: *tam64=(&s) olarak *tam64; ver *p; }
küresel değişken ps2_irq_klavye: tam64=0;
küresel değişken ps2_irq_fare: tam64=0;
küresel değişken ps2_irq_hata: tam64=0;
küresel değişken ps2_paket_kimligi: tam32=0;
%s
işlev koy(s: tam32,b: tam32) { güvensiz { ps2_halka_koy(s olarak dtam8,b olarak dtam8); } }
yapı Sayim { olay: tam32; dogru_: tam32; }
// Okuyucuda ne varsa çöz. Her geçerli olay sağa 9 birim, düğmesiz ve tekersizdir.
işlev bosalt(d: &değişken FareDurumu,s: &değişken Sayim) {
    değişken b: tam32=0;
    iken b>=0 {
        güvensiz { b=ps2_halka_oku(ps2_irq_fare); }
        eğer b>=0 {
            eşleş fare_bayt(d,b) { hiç=>{} değer(o)=>{
                s.olay=s.olay+1;
                eğer o.dx==9 ve o.dy==0 ve o.dz==0 ve değil o.sol ve değil o.sag ve değil o.orta { s.dogru_=s.dogru_+1; }
            } }
        }
    }
}
işlev paket(n: tam32,boy: tam32) {
    değişken i: tam32=0;
    iken i<n { koy(33,8); koy(33,9); koy(33,0); eğer boy==4 { koy(33,0); } i=i+1; }
}
işlev bak(ad: metin,s: &Sayim,n: tam32) -> tam32 {
    yazdir(metin_birlestir(ad,metin_birlestir(metin_birlestir(tam_metin(s.olay olarak tam64),"/"),tam_metin(s.dogru_ olarak tam64))));
    eğer s.olay==n ve s.dogru_==n { ver 0; }
    yazdir("  HATA"); ver 1;
}
işlev dene(boy: tam32,dolu: tam32) -> tam32 {
    güvensiz { ps2_paket_kimligi=0; eğer boy==4 { ps2_paket_kimligi=3; } ps2_irq_fare=ps2_halka_yeni(yanlış); }
    değişken d: FareDurumu=fare_yeni(boy==4);
    değişken kusur: tam32=0;
    değişken s: Sayim=Sayim {olay:0,dogru_:0};
    paket(400,boy); bosalt(&değişken d,&değişken s); kusur=kusur+bak("tasma ",&s,dolu);
    s=Sayim {olay:0,dogru_:0};
    paket(50,boy); bosalt(&değişken d,&değişken s); kusur=kusur+bak("sonra ",&s,50);
    // Paketin ortasında boşaltılan halka.
    s=Sayim {olay:0,dogru_:0};
    paket(400,boy); koy(33,8); bosalt(&değişken d,&değişken s);
    koy(33,9); koy(33,0); eğer boy==4 { koy(33,0); }
    paket(50,boy); bosalt(&değişken d,&değişken s); kusur=kusur+bak("yarim ",&s,dolu+50);
    // Eşlik hatası yalnız kendi paketini düşürür.
    s=Sayim {olay:0,dogru_:0};
    koy(33,8); koy(161,255); koy(33,0); eğer boy==4 { koy(33,0); }
    paket(50,boy); bosalt(&değişken d,&değişken s); kusur=kusur+bak("eslik ",&s,50);
    // Akış paketin ortasından başlarsa 3. bit hizalar.
    s=Sayim {olay:0,dogru_:0};
    koy(33,0); paket(50,boy); bosalt(&değişken d,&değişken s); kusur=kusur+bak("hiza ",&s,50);
    ver kusur;
}
işlev main() -> tam32 {
    değişken kusur: tam32=dene(4,255)+dene(3,341);
    // Klavye taşması ek kuyruğa gider, sıra korunur.
    güvensiz { ps2_irq_klavye=ps2_halka_yeni(doğru); }
    değişken i: tam32=0;
    iken i<3000 { koy(1,i%%251); i=i+1; }
    i=0;
    değişken esit: tam32=0;
    iken i<3000 {
        değişken b: tam32=0;
        güvensiz { b=ps2_halka_oku(ps2_irq_klavye); }
        eğer b==i%%251 { esit=esit+1; }
        i=i+1;
    }
    eğer esit!=3000 { yazdir("klavye HATA"); kusur=kusur+1; }
    eğer kusur==0 { yazdir("PS2 HALKA OK"); ver 0; }
    ver 1;
}
'''


def kos(w, derleyici, rt, kaynak):
    b = kaynak.index('sabit PS2_EK'), kaynak.index('// LED yanıtı beklenirken')
    c = kaynak.index('çıplak işlev ps2_halka_yeni('), kaynak.index('çıplak işlev ps2_halka_var(')
    metin = kaynak[b[0]:b[1]]+kaynak[c[0]:c[1]].replace('malloc(boy) olarak tam64', 'halka_ayir(boy)')
    (w/'t.kem').write_text(ANA % metin, encoding='utf-8')
    with open(w/'t.ll', 'wb') as f:
        assert subprocess.run([derleyici, '--llvm', 't.kem'], cwd=w, stdout=f).returncode == 0
    subprocess.run(['clang', '-w', '-O1', '-x', 'ir', w/'t.ll', '-x', 'none', rt, '-lm', '-lpthread', '-o', w/'t'], check=True)
    r = subprocess.run([w/'t'], capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout


BOZ = [('taşma', 'eğer 1023-((*wp-*rp)&1023)<paket { *at=1 olarak tam64; }', ''),
       ('eşlik', ' eğer hatali { *at=1 olarak tam64; }\n', ''),
       ('hiza', 'eğer değil hatali ve ((b olarak tam32)&8)==0 { ver; }', ''),
       ('teker', 'eğer ps2_paket_kimligi==3 { paket=4; }', ''),
       ('klavye', '*ek=b; *bit=(yaz+1)&4095; ver;', 'ver;')]

if __name__ == '__main__':
    derleyici, rt = (str(Path(a).resolve()) for a in sys.argv[1:3])
    with TemporaryDirectory() as td:
        w = Path(td)
        (w/'drivers/ps2').mkdir(parents=True)
        (w/'drivers/ps2/fare.kem').write_bytes((KOK/'drivers/ps2/fare.kem').read_bytes())
        s = KAYNAK.read_text(encoding='utf-8')
        kod, cikti = kos(w, derleyici, rt, s)
        print(cikti)
        assert kod == 0
        for ad, eski, yeni in BOZ:
            assert s.count(eski) == 1, ad
            kod, cikti = kos(w, derleyici, rt, s.replace(eski, yeni))
            assert kod == 1 and 'HATA' in cikti, (ad, kod, cikti)
            print('KIRMIZI', ad)
