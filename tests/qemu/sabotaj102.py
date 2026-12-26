"""Yalnız geçici birleşik ARM kaynakları. Her satır ayrı bir konukta sınanır."""
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dalga43_arm

from ag_arm_derle import derle
from bekle import BeklemeAsimi, bekle
import kabuk102
import ramfb102 as masa102

# Aynı imajdaki değişiklikler farklı konuklarda yürütülen bağımsız yolları hedefler.
# Derleme hatası, ölen konuk ya da beklenmeyen bir hücrede takılma başarı sayılmaz.
DENEYLER = [
    [
        ('kabuk', 'ekran_cift_yaz(k.aciklama); ver tamam(doğru);',
         'ekran_cift_yaz(k.ad); ver tamam(doğru);', 'yardim pwd'),
    ],
    [
        ('terminal', 'h.geri=h.geri+8;', 'h.geri=h.geri+7;', "'echo "+masa102.TR+"' (200, 188)"),
        ('dosya', 'ver arf_masa_dosya_islem(d,hedef,FatYazIslem::DizinOlustur);',
         'ver hata("klasor");', "'İşlem tamamlandı' (104, 108)"),
        # ELF durumu sonraki dilimde kabuk kaydına geri yazılır. İkisini birlikte boz.
        ('kabuk', 'kg_yaz64(y.surec+24,5); }\n                    y.durum=4;',
         'kg_yaz64(y.surec+24,1); }\n                    y.durum=1;', 'isler'),
    ],
    [
        ('terminal', 'satir_yapistir(&değişken satir,a.pano);',
         'satir_yapistir(&değişken satir,"");', "'echo "+masa102.TR+"' (200, 172)"),
        ('dosya', 'du_geri_al(&değişken a.belge,&değişken a.gecmis,t.kod==21)',
         'du_geri_al(&değişken a.belge,&değişken a.gecmis,doğru)', "'eski eski "+masa102.TR+"' (120, 100)"),
        ('kabuk', 'ekran_cift_yaz(kb_alinti_ac(arg));', 'ekran_cift_yaz(arg);', 'echo "a | b"'),
    ],
    [
        ('terminal', 'a.izle_onay=dizi_al(p.isler,a.izle_sec).no;', 'a.izle_onay=0;',
         "'Sonlandır? Enter/Esc' (104, 156)"),
        ('dosya', 'a.yakin=tarama_yakinlik(a.yakin,tus.unicode);', 'a.yakin=1;', 'RAMFB 2x resim'),
        ('kabuk', 'y.kod=143;', 'y.kod=130;', 'echo $?'),
    ],
    [
        ('terminal', 'değilse eğer h.is_no>0 { av_is_komut(d,p,"sonlandir",',
         'değilse eğer h.is_no>0 { av_is_komut(d,p,"arka",', "'^C' (200, 188)"),
        ('dosya', 'arf_resim_gec(d,a,kod==333);', 'a.yakin=1;', 'RAMFB 1x resim'),
        ('kabuk', 'bm_esit(cmd,"kopyala") { ver "cp";', 'bm_esit(cmd,"kopyala") { ver "yok";',
         'kopyala /ev/son /ev/iki'),
    ],
    [
        ('terminal', 'arf_izle_sec(p,a,yon); arf_izle(p,a);', 'arf_izle(p,a);',
         "'İş 3 calistir /ev/bin/iki.ks' (104, 156)"),
        ('dosya', 'ver kd_kopyala(d,src,dst,a.duzen==12);', 'ver hata("kopya");',
         "'İşlem tamamlandı' (104, 108)"),
        ('kabuk', 'ver av_acik_komut(d,p,v);', 'ver av_acik_komut(d,p,s);', 'yankila bir iki'),
    ],
    [
        ('pencere', 'veya (kod==57 ve (tus.degistirici&7)==6) {', 'veya doğru {', 'canlı öbek'),
        ('kabuk', 'p.donuyor=doğru; p.son_kod=kod;', 'p.donuyor=doğru; p.son_kod=0;', 'echo $?'),
        ('dosya', 'tamam(g)=>{ver hata("Hedef zaten var");}', 'tamam(g)=>{ver hata("dolu");}',
         "'Hedef zaten var' (104, 108)"),
    ],
    [
        ('terminal', 'gen: tam32=(p.gen-16)/(8*a.olcek);', 'gen: tam32=32;',
         "'"+masa102.TR+'1234567890'*2+masa102.TR+"' (200, 188)"),
        ('kabuk', 'kb_oku_kaydet(p.ortam,ad,kb_oku_satir(b))', 'kb_oku_kaydet(p.ortam,ad,tamam("bozuk"))',
         'echo $AD'),
        ('dosya', 'a.duzen==12);', 'yanlış);', 'taşıma'),
    ],
]


def dene(w, imaj, ad, hedef, programlar):
    try:
        if ad == 'kabuk':
            kabuk102.arm(w, imaj, 2, programlar)
        else:
            w.mkdir()
            # Sadece beklenen bozuk karede beklemeyi kısalt.
            def izle(isim, *args, **kw):
                if isim.endswith(hedef):
                    kw['sure'] = 4
                return bekle(isim, *args, **kw)

            with patch.object(dalga43_arm, 'bekle', izle), patch.object(masa102, 'bekle', izle):
                masa102.kos(w, imaj, ad)
    except BeklemeAsimi as e:
        if ad == 'kabuk' or e.kod is not None or not e.ad.endswith(hedef):
            raise
    except AssertionError as e:
        if not e.args or not isinstance(e.args[0], tuple) or e.args[0][0] != hedef:
            raise
    else:
        raise AssertionError(('Sabotaj yakalanmadı', ad, hedef))
    print('Yakalandı', ad, hedef, flush=True)


def kos():
    with TemporaryDirectory(dir='build', prefix='s102-') as td:
        w = Path(td).resolve()
        programlar = kabuk102.arm_elfleri(w, 'build/codegen')
        imaj = ramfb_eski.imaj().resolve()
        kabuk102.arm(w/'kabuk', imaj, 2, programlar)
        for ad in ('terminal', 'dosya', 'pencere'):
            (w/ad).mkdir()
            masa102.kos(w/ad, imaj, ad)
    for grup in DENEYLER:
        with TemporaryDirectory(dir='build', prefix='s102-') as td:
            w = Path(td).resolve()
            t = ramfb_eski.metin()
            for _, eski, yeni, _ in grup:
                assert t.count(eski) == 1 and eski != yeni, eski
                t = t.replace(eski, yeni)
            kaynak = w/'bozuk.kem'
            kaynak.write_text(t, encoding='utf-8')
            imaj = derle(w, Path('build/codegen'), kaynak)
            for ad, _, _, hedef in grup:
                dene(w/ad, imaj, ad, hedef, programlar)


if __name__ == '__main__':
    kos()
