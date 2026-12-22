"""Tüketiciyi koşturmadan seri komutun dolu kuyruğu reddettiğini sına."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess


def dene():
    kok = Path('test/ornekler')
    kaynak = (kok/'kem_os_x86_vfs_ortak.kem').read_text(encoding='utf-8')
    kabuk = (kok/'kem_os_x86_kabuk.kem').read_text(encoding='utf-8')
    ortak = (kok/'kem_os_vfs_ortak.kem').read_text(encoding='utf-8')

    def islev(s, ad):
        i = s.index('işlev '+ad+'(')
        return s[i:s.index('\n}', i)+2]+'\n'

    # Yalnız kapasiteyi etkileyen alanlar. Başarılı tuş ve fare teslimini
    # PXE konuğunda, dolu durumda hiçbir yazma yapılmadığını burada ölç.
    kod = '''
yapı TusHamOlay { kod:tam32; unicode:tam32; bas:tam32; degistirici:tam32; }
yapı FareOlayi { dx:tam32; dy:tam32; dz:tam32; sol:mantıksal; sag:mantıksal; orta:mantıksal; }
yapı KsvBaglam { olay_adet:tam32; fare_dolu:mantıksal; fare_mutlak:mantıksal; fare_sira:FareOlayi; }
yapı Ekran { gen:tam32; yuk:tam32; }
sabit KSV_TUS_KAPASITE: tam32=2;
küresel değişken ks_masa_pid: tam64=1;
küresel değişken ksv_hazir_pid: tam64=1;
işlev bm_yaz(s: metin) {}
işlev ksv_tus_kuyruk(b: &değişken KsvBaglam,o: TusHamOlay) -> tam64 {
    b.olay_adet=b.olay_adet+1; ver 0;
}
'''
    kod += islev(kabuk, 'bm_esit')+islev(kabuk, 'kd_sayi_arg')
    kod += islev(ortak, 'kd_bosluk')+islev(ortak, 'kd_kalan')
    kod += next(s for s in ortak.splitlines() if s.startswith('işlev kd_bas('))+'\n'
    kod += kaynak[kaynak.index('küresel değişken ksv_kayit_pid:'):kaynak.index('işlev ksv_fare_cikar(')]
    kod += '''
işlev main() -> tam32 {
    değişken b: KsvBaglam=KsvBaglam {olay_adet:1,fare_dolu:doğru,fare_mutlak:yanlış,
        fare_sira:FareOlayi {dx:3,dy:0,dz:0,sol:yanlış,sag:yanlış,orta:yanlış}};
    değişken e: Ekran=Ekran {gen:640,yuk:480};
    güvensiz { ksv_kayit_pid=1; }
    için s: ["tus 30 97 2 0","fare 4 5 1"] {
        eşleş ksv_kayit_komut(s,&değişken b,e) {
            hata(m)=>{ eğer değil bm_esit(m,"masa kuyruk dolu") { ver 1; } }
            tamam(ok)=>{ver 2;}
        }
    }
    eğer b.olay_adet!=1 veya b.fare_sira.dx!=3 { ver 3; }
    eşleş ksv_kayit_komut("tus 30 97 1 0",&değişken b,e) {
        hata(m)=>{ver 4;} tamam(ok)=>{}
    }
    eğer b.olay_adet!=2 { ver 5; }
    ver 0;
}
'''
    with TemporaryDirectory(dir='build', prefix='kuyruk76-') as tmp:
        yol = Path(tmp)/'kuyruk.kem'
        yol.write_text(kod, encoding='utf-8')
        subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], check=True)
