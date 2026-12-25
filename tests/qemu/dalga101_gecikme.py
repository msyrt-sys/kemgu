"""1 kHz deneyinde IRQ girişinden sonraki ilk sayaç okuması. Konuk saati, fiziksel süre değil."""
from pathlib import Path

from dalga101_fp import tek
import gorev_bellek_kahin as gb


def gecikme(ad):
    if ad == 'arm':
        saat = 'hz=kz_cntfrq(); kem_timer_aralik=hz/1000; kz_cntv_tval(kem_timer_aralik);'
        ornek = '''değişken v: tam64=0;
    güvensiz { satıriçi_asm { mimari:arm64 şablon:r#"mrs $0, cntv_cval_el0"# çıktı("=r",&v) } }
    ver kgic_sayac()-v;'''
    else:
        # PIT kip 2. python3 -c 'print(divmod(round(1193182/1000),256))'
        saat = '''hz=1193182;
        kem_port_yaz8(67 olarak dtam16,52 olarak dtam8);
        kem_port_yaz8(64 olarak dtam16,169 olarak dtam8);
        kem_port_yaz8(64 olarak dtam16,4 olarak dtam8);'''
        ornek = '''kem_port_yaz8(67 olarak dtam16,0 olarak dtam8);
    değişken alt: tam64=kem_port_oku8(64 olarak dtam16) olarak tam64;
    değişken ust: tam64=kem_port_oku8(64 olarak dtam16) olarak tam64;
    ver 1193-ust*256-alt;'''

    def giris(s):
        imza = 'çıplak işlev kdl_irq_isle(sp: tam64) -> tam64 {'
        return tek(s, imza, imza+'''
    eğer d101_say<512 {
        kg_yaz64(d101_iz+d101_say*8,d101_ornek());
        d101_say=d101_say+1;
    }
''')

    kod = '''
küresel değişken d101_say: tam64=512;
küresel değişken d101_iz: tam64=0;
çıplak işlev d101_ornek() -> tam64 { ORNEK }
işlev main() -> tam32 {
    değişken hz: tam64=0;
    güvensiz {
        d101_iz=malloc(4096) olarak tam64;
        eğer d101_iz==0 { ver 1; }
        kdl_kesme_kur(); kdl_timer_baslat(); SAAT
        // İlk açılışta eski PIT böleninden bekleyen bir kesme olabilir.
        değişken t: tam64=kem_tik_oku();
        iken kem_tik_oku()==t { }
        d101_say=0;
        t=kem_tik_oku();
        iken kem_tik_oku()-t<513 { }
        kg_irq_kapat();
        gb_sayi(hz);
        değişken i: tam64=0;
        iken i<d101_say { gb_alan(" ",kg_oku64(d101_iz+i*8)); i=i+1; }
        gb_bayt(10); gb_yaz("GB SON"); gb_bayt(10);
    }
    ver 0;
}
'''.replace('ORNEK', ornek).replace('SAAT', saat)
    with gb.calisma_dizini(prefix='d101-g-') as td:
        w = Path(td)
        ortak = Path(gb.__file__).with_name('gorev_bellek_konuk.kem').read_text(encoding='utf-8')
        ek = w/'ek.kem'
        ek.write_text(ortak.split('// --- HEAP ---')[0]+kod, encoding='utf-8')
        imaj = gb.derle(w, ad, konuk=ek, duzenle=giris)
        metin, tani, _ = gb.calistir(w, ad, imaj, shift=5, sure=20)
        assert not tani and metin.endswith('\nGB SON\n'), (metin[-150:],tani)
        hz, *ornekler = map(int, metin.splitlines()[0].split())
        assert len(ornekler) == 512 and hz>0
        s = sorted(round(x*10**9/hz) for x in ornekler)
        assert s[0]>=0 and s[-1]<10**6, (s[0],s[-1])
        print(ad,'IRQ 512 örnek, ns p50/p99/en çok',s[255],s[506],s[-1],flush=True)
