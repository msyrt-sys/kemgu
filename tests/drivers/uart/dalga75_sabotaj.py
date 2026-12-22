"""Dalga 75. Üç mutasyon yalnız geçici kopyalarda, takım dışında koşulur."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import dalga75

KAYNAK = Path('test/ornekler/kem_os_x86_kabuk.kem')
YAZ = '    değişken iki: mantıksal = bm_esit(cmd,"yaz")'
DENEY = {
    'sizinti': (YAZ, '''    eğer bm_esit(cmd,"yaz") { güvensiz { değişken sizan: tam64=malloc(64) olarak tam64; } }
'''+YAZ, 'eğilim: cekirdek_heap'),
    'dusur': ('değilse { ag_tcp_yankila(s,n); }', '''değilse eğer ag_tcp_bitti%5==4 {
                tcp_oku(s,buf,0,n); tcp_kapat_iste(s);
            } değilse { ag_tcp_yankila(s,n); }''', 'TCP 5:'),
    'silme': (YAZ, '''    eğer bm_esit(cmd,"sil") { ver tamam(doğru); }
'''+YAZ, 'HATA bulunamadi'),
}


def dene(ad):
    once, sonra, beklenen = DENEY[ad]
    with TemporaryDirectory(dir='build', prefix='h5-'+ad+'-') as tmp:
        kok = Path(tmp).resolve()
        kaynak = kok/KAYNAK.name
        kod = KAYNAK.read_text(encoding='utf-8')
        assert kod.count(once) == 1
        kaynak.write_text(kod.replace(once, sonra), encoding='utf-8')
        for c in ('kemgu', 'codegen'):
            w = kok/c
            subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env=dict(
                os.environ, UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
                UEFI_DERLEYICI='build/'+c, UEFI_KAYNAK=str(kaynak), KEMGU_CEKIRDEK_ONBELLEK='0'))
            try:
                dalga75.deney(w, c, dalga75.KISA)
            except (ValueError, AssertionError) as hata:
                if beklenen not in str(hata):
                    raise
                print(ad, c, 'beklenen kırmızı', str(hata)[:145], flush=True)
            else:
                raise AssertionError(f'{ad} {c} saptanmadı')


if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as havuz:
        list(havuz.map(dene, DENEY))
