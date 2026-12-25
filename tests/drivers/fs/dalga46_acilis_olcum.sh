#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh
export PYTHONPATH=tests/qemu:tools
export PYTHONDONTWRITEBYTECODE=1

mkdir -p build/dalga46
w=$(calisma_ac build/dalga46/acilis-olcum)
calisma_izle "$w"
p=test/ornekler/kem_os_x86_kabuk.kem
python3 -B - "$p" "$w/kem_os_x86_kabuk.kem" <<'PY'
from pathlib import Path
import sys

s = Path(sys.argv[1]).read_text(encoding='utf-8')
# Yalnız ölçüm çekirdeğine sayaç ekle. Ölçüm sırasında seri çıktı üretme.
def degistir(ara, yeni):
    global s
    assert s.count(ara)==1, ara
    s = s.replace(ara,yeni)

def aralik(bas,son,ad,*,tani=False):
    degistir(bas, f'değişken d88_{ad}_bas: tam64=bm_tsc_oku();\n    '+bas)
    ek = f'güvensiz {{ d88_{ad}=d88_{ad}+(bm_tsc_oku()-d88_{ad}_bas); }}'
    if tani:
        ek = 'eğer tani { '+ek+' }'
    degistir(son, ek+'\n    '+son)

adlar = ('ac','tampon','fat','yaz','flush','yaz_adet','flush_adet')
s += ''.join(f'\nküresel değişken d88_{ad}: tam64=0;\n' for ad in adlar)
aralik('eşleş kd_esp_yazma_hazirla(d,no) { hata(e)=>{ver hata(e);}',
       'değişken gunluk: Dizi<dtam8> = kd_log_goruntu(KD_ESP_ASAMA_SINIRI+1,','ac')
aralik('değişken gunluk: Dizi<dtam8> = kd_log_goruntu(KD_ESP_ASAMA_SINIRI+1,',
       'eşleş yeni {\n        hata(e)=>{ver hata(e);}\n        tamam(veri)=>{','tampon')
aralik('// Aynı planın I/O tekrarları tarama imlecini paylaşır.',
       'değişken r: sonuç<mantıksal,metin> = kd_yaz_uygula(&değişken a,&değişken k,p,tani);',
       'fat',tani=True)

for ad, cagri in [('yaz','bd_ham_yaz(a,lba,b)'), ('flush','bd_flush(a)')]:
    satir = 'ver '+cagri+';'
    bas = s.index('işlev kd_tani_'+('koy' if ad=='yaz' else 'flush')+'(')
    son = s.index('\n}',bas)
    govde = s[bas:son]
    assert govde.count(satir)==1
    degistir(govde, govde.replace(satir, f"""
        değişken ilk: tam64=bm_tsc_oku();
        değişken sonuc: sonuç<mantıksal,metin> = {cagri};
        güvensiz {{
            d88_{ad}=d88_{ad}+(bm_tsc_oku()-ilk);
            d88_{ad}_adet=d88_{ad}_adet+1;
        }}
        ver sonuc;"""))
once = '    kd_acilis_asama_esp(d,14);'
degistir(once, '    kap_damga("d46_once");\n'+once+"""
    kap_damga("d46_son");
    güvensiz {
        kap_dok("D88_PLAN",d88_ac,d88_tampon,d88_fat);
        kap_dok("D88_YAZ",d88_yaz,d88_flush,d88_yaz_adet);
        kap_dok("D88_FLUSH",d88_flush_adet,0,0);
    }""")
Path(sys.argv[2]).write_text(s,encoding='utf-8')
PY
# Sıralı çiftler iki QEMU örneğinin açılış zamanlamasının çakışmasını önler.
d=codegen
UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK="$w/kem_os_x86_kabuk.kem" \
  UEFI_CALISMA_DIZINI="$w/$d" UEFI_DERLEYICI="build/$d" bash test/bm_x86_uefi_harness.sh
python3 -B tests/qemu/dalga46_acilis_olcum.py "$w/$d" "$@"
