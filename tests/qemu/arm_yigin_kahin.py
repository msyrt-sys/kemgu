"""ARM64 kullanıcı yığını koruma sayfası: sınır işlevi, L3 girdileri ve EL0 çeviri hatası (FAR/ESR)."""
from pathlib import Path
import re
import struct
import sys

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller

KG_USER_MIN = 0x42000000
KAP_OZEL = 0x421F0000
KAP_KAYIT, KAP_BOY = 4224, 160


def kos(w, derleyici):
    imaj = deney_derle(w, 'arm_yigin_konuk.kem', derleyici=derleyici)
    sim = semboller(imaj.with_suffix('.elf'))
    with makine(w, imaj, Path('build/kem_user.elf'), 2, hizlandirici(), 3) as (q, p, seri):
        b = bekle('ARM yığın süreçleri', seri.read_bytes,
                  lambda b: b'ARM YIGIN SON' in b or b'KURULUM HATA' in b, sure=15, surec=p)
        q.call('stop')
        assert re.search(rb'^ARM YIGIN SINIR 1 0 0\r?$', b, re.M), b[-400:]
        assert b'ARM YIGIN SON' in b, b[-400:]
        d = sayac(q, w, sim['kap_etkin'])
        kayit = list(struct.iter_unpack(f'<{KAP_BOY//8}Q', bellek(q, w, d+KAP_KAYIT, 2*KAP_BOY)))
        # PID 1: yığını sınırın 16 bayt altına yazdı → EL0 veri iptali, çeviri hatası (WnR=1, DFSC seviye 3).
        esr = (1 << 64)-kayit[0][5]
        far = kayit[0][19]
        assert esr >> 26 == 0x24 and esr & 0x7f == 0x47 and far == KAP_OZEL-16, ('ESR/FAR', hex(esr), hex(far))
        # PID 2: tam sınıra yazdı → normal çıkış (svc 13 kodu 0).
        assert [r[3] for r in kayit] == [4, 4] and kayit[1][5] == 0, kayit
        for r in kayit:
            pte = r[14]+((KAP_OZEL-KG_USER_MIN)//4096-1)*8
            koruma, ilk_yigin = struct.unpack('<2Q', bellek(q, w, pte, 16))
            assert koruma == 0 and ilk_yigin & 3 == 3, ('L3 koruma girdisi', hex(koruma), hex(ilk_yigin))
        print(f'ARM YIGIN {derleyici.name}: sınır 1/0/0, koruma L3=0, ESR={esr:#x} FAR={far:#x}, PID 2 çıkış 0')


if __name__ == '__main__':
    for derleyici in (Path('build/kemgu'), Path('build/codegen')):
        with calisma_dizini(prefix='arm-yigin-') as td:
            kos(Path(td), derleyici)
