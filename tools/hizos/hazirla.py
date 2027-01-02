"""Deney çekirdeği ve konuk programları. Yalnız geçici kopyada iki ek komut."""
from pathlib import Path
import os
import re
import subprocess
from dalga43_surec import CEKIRDEK
from surec_elf import derle

DENEY = Path('tests/hizos173')
DERLEYICI = 'build/codegen'


def dilim(elf):
    # BSP ve AP için derlenmiş gerçek çağıranları ayrı say.
    for ad in ('kxs_bir_dilim', 'kxs_smp_isci'):
        kod = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn',
                                       '--disassemble-symbols='+ad, elf], text=True)
        cr = len(re.findall(r',\s*%cr[04]\b', kod))
        cift = (kod.count('fxsave64'), kod.count('fxrstor64'))
        print(ad, 'CR yazımı', cr, 'FP kayıt ve yükleme', cift)
        assert cr == 0 and cift == (1, 1), ad
        assert 'fninit' in kod and 'ldmxcsr' in kod, ad


def cekirdek(w):
    kod = CEKIRDEK.read_text(encoding='utf-8')
    kanca = '    eğer bm_esit(cmd,"bildir") { ver kb_bildir(d,kb_yazi(arg)); }'
    assert kod.count(kanca) == 1
    kod = kod.replace(kanca, '''    eğer bm_esit(cmd,"blok173") { ver hiz173_disk(d,arg); }
    eğer bm_esit(cmd,"sec173") { ver hiz173_sec(kd_sayi_arg(arg)); }
'''+kanca)
    kaynak = w/CEKIRDEK.name
    kaynak.write_text(kod+'\n'+(DENEY/'cekirdek.kem.in').read_text(encoding='utf-8'), encoding='utf-8')
    # Mevcut tarif, aynı nesneler ve önbellek anahtarı. Birleşik metne
    # sayaçlar anahtar hesaplanmadan önce girer. Asıl tarif değişmez.
    yol = Path('test/bm_x86_uefi_harness.sh')
    tarif = yol.read_text(encoding='utf-8')
    adim = 'cat $RT "$KAYNAK" > "$W/comb.kem"'
    assert tarif.count(adim) == 1
    tarif = tarif.replace(adim, adim+'\npython3 -IB tools/hizos/ekle.py "$W/comb.kem"')
    subprocess.run(['bash', '-c', tarif, yol], check=True, env=dict(
        os.environ, UEFI_DERLEYICI=DERLEYICI, UEFI_CALISMA_DIZINI=str(w),
        UEFI_YALNIZ_DERLE='1', UEFI_KAYNAK=str(kaynak)))
    dilim(w/'k.elf')


def program(w):
    # mt_ayir ve mt_iade mevcut kullanıcı kitaplığından gelir.
    kaynak = w/'is.kem'
    kutuphane = Path('runtime/kullanici/ortak/kem_metin_arac.kem')
    kaynak.write_bytes(kutuphane.read_bytes()+b'\n'+(DENEY/'is.kem').read_bytes())
    derle(DERLEYICI, kaynak, w/'is.elf')
    iz = w/'iz.kem'
    iz.write_bytes(Path('tests/drivers/hiz179/yalitim.kem.in').read_bytes())
    derle(DERLEYICI, iz, w/'iz.elf')
    return {ad: (w/ad).read_bytes() for ad in ('is.elf', 'iz.elf')}
