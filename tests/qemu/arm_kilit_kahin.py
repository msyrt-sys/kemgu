"""Bilet sırasını ve her işlemcinin payını paylaşılan sayacın dışında doğrular."""
import argparse
from collections import deque
import os
from pathlib import Path
import re
import struct
from time import monotonic

from arm_deney_derle import deney_derle
from arm_smp_kahin import cpu_aff, makine
from bekle import BeklemeAsimi, bekle
from cpu_cekisme import canlilik_karar, cpu_mesgul, sessizi_bekle, tum_cpular, yuk_taramasi
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def zamanlama_oku(cpular):
    return {c['cpu-index']: tuple(map(int, Path(f"/proc/{c['thread-id']}/schedstat").read_text(encoding='ascii').split()))
            for c in cpular}


def bilet_dogrula(biletler):
    assert all(bilet == (i,) for i, bilet in enumerate(biletler)), 'Bilet sırası bozuldu'


def kismi_dogrula(satirlar, toplam, biletler, verilen, sunulan, ornekler):
    n = len(satirlar)
    yazim = sum(s[37] for s in satirlar)
    assert toplam == yazim > 0, (toplam, yazim)
    assert 0 <= toplam - sunulan <= 1 and 0 <= verilen - sunulan <= n
    # Hazır işçi, tamamlanan ve yazılan iş sayaçları, panik bayrağı.
    assert all(s[35] == 1 and s[46] == 0 and 0 <= s[37] - s[36] <= 1 and s[37] <= 2048
               for s in satirlar), 'Yerel yazım veya çekirdek durumu geçersiz'
    assert len(ornekler) >= 2 and toplam > ornekler[0], 'Son örneklerde bilet ilerlemesi yok'
    bilet_dogrula(biletler)


class KilitSuresi(BeklemeAsimi):
    '''Yalnız kısmi bilet ve ilerleme doğrulandıktan sonra yükselir.'''


def dene(imaj, hiz, gic, n, sabit=None, *, tani=False):
    # Doğrulanmış kısmi turda da geçici QEMU dizini kapansın. Tamamlanmayan
    # tur tek başına başarı vermez. Çekişme kararını çağıran kapı verir.
    asim = olc(imaj, hiz, gic, n, sabit, tani)
    if asim is not None:
        raise asim


def kilit_bekle(gunluk, surec, ornekler, tik):
    # kdl_timer_baslat ve BSP, CNTFRQ/100 ile kurulan tek kem_tik sayacını
    # kullanır. Bekle'nin 80 sn konak tavanı durmuş bir konuğu da sınırlar.
    return bekle('ARM bilet kilidinin son sayacı', gunluk,
                 lambda s: re.search(rb'^ARM KILIT (?:SAYAC [0-9a-f]+|.* HATA)\r?\n', s, re.M),
                 sure=20, surec=surec, ilerleme=lambda _: ornekler[-1] if ornekler else 0,
                 saat=lambda: tik()/100)


def olc(imaj, hiz, gic, n, sabit, tani):
    sim = semboller(imaj.with_suffix('.elf'))
    tarama = yuk_taramasi()
    with calisma_dizini(prefix='arm-kilit-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), n, hiz, gic) as (q, p, seri):
            cpular = q.call('query-cpus-fast') if sabit or tani else []
            if sabit:
                for cpu in cpular:
                    assert os.sched_getaffinity(cpu['thread-id']) == sabit
            zamanlama = zamanlama_oku(cpular) if tani else {}
            bas = monotonic()
            sonraki = bas + 1
            ornekler = deque(maxlen=4)

            def gunluk():
                nonlocal sonraki
                s = seri.read_bytes()
                simdi = monotonic()
                if simdi >= sonraki:
                    k = sayac(q, w, sim['kak_deney_alani'])
                    if k:
                        sira, servis, _, sahip, _, _, _, _, toplam = struct.unpack('<9Q', bellek(q, w, k, 72))
                        ornekler.append(toplam)
                        if tani:
                            print(f'ARM ilerleme {simdi-bas:.3f} sn sayaç={toplam} '
                                  f'bilet={servis}/{sira} sahip={sahip}', flush=True)
                    sonraki = simdi + 1
                return s

            sure_siniri = None
            try:
                kilit_bekle(gunluk, p, ornekler, lambda: sayac(q, w, sim['kem_tik']))
            except BeklemeAsimi as hata:
                if hata.kod is not None:
                    raise
                sure_siniri = (('ARM bilet kilidi konak tavanı', 80) if monotonic()-bas >= 80
                               else ('ARM bilet kilidi konuk saati', 20))
            finally:
                q.call('stop')
                alan = sayac(q, w, sim['kas_kayitlar'])
                k = sayac(q, w, sim['kak_deney_alani'])
                if alan and k:
                    ham = bellek(q, w, alan, 512*n)
                    satir = list(struct.iter_unpack('<64Q', ham))
                    biten = [r[36] for r in satir]
                    yazim = sum(r[37] for r in satir)
                    toplam = sayac(q, w, k+64)
                    print(f'ARM KILIT {hiz} v{gic} n={n} sayaç={toplam} yerel yazım={yazim} '
                          f"konuk={sayac(q, w, sim['kem_tik'])/100:.2f} sn "
                          f'kayıp={yazim-toplam} Atomic={sayac(q,w,k+40)} biten={biten} süre={monotonic()-bas:.3f} sn', flush=True)
                    if tani:
                        for no, son in zamanlama_oku(cpular).items():
                            calisma, bekleme, gecis = (a-b for a, b in zip(son, zamanlama[no], strict=True))
                            print(f'ARM host vCPU {no} çalışma={calisma/1e6:.1f} ms '
                                  f'koşulabilir bekleme={bekleme/1e6:.1f} ms geçiş={gecis}', flush=True)
            assert alan and k and len(cpu_aff(q, w, sim)) == len(q.call('query-cpus-fast')) == n
            seri_verisi = seri.read_bytes()
            es = re.search(rb'^ARM KILIT SAYAC ([0-9a-f]+)\r?$', seri_verisi, re.M)
            if not es:
                hata = re.search(rb'^ARM KILIT .* HATA\r?$', seri_verisi, re.M)
                zaman_hatasi = hata[0].rstrip() == b'ARM KILIT ZAMAN HATA' if hata else sure_siniri
                if zaman_hatasi:
                    # Tüm işler bittiyse sonraki FIFO evresi de doğrulanmalı.
                    assert 0 < toplam < n * 2048 and sayac(q, w, k+96) == 1
                    biletler = struct.iter_unpack('<Q', bellek(q, w, k+256, toplam*8))
                    kismi_dogrula(satir, toplam, biletler, sayac(q, w, k), sayac(q, w, k+8), ornekler)
                    if tarama:
                        print('YUK_ILERLEME sure-siniri', flush=True)
                        return
                    ad, sure = ('ARM KILIT ZAMAN HATA', 12) if hata else sure_siniri
                    return KilitSuresi(ad, sure, p.poll(), (list(ornekler), toplam, biten))
                raise AssertionError(hata[0].decode('ascii', errors='replace') if hata else 'ARM KILIT sayacı yok')
            assert int(es[1],16) == toplam == yazim == n * 2048
            beklemeler = list(struct.unpack(f'<{n}Q', bellek(q, w, k+256+toplam*8, n*8)))
            sat = re.findall(rb'^ARM KILIT CPU ([0-9a-f]+) IS ([0-9a-f]+) BEKLE ([0-9a-f]+)\r?$', seri.read_bytes(), re.M)
            assert [tuple(int(x,16) for x in u) for u in sat] == list(zip(range(n),biten,beklemeler))
            print(f'ARM bekleme CNTVCT={beklemeler} CNTFRQ={satir[1][19]}', flush=True)
            assert min(beklemeler) > 0
            assert biten == [2048]*n and sayac(q, w, k+96) == 1
            assert [r[38] for r in satir[1:]] == list(range(n-1, 0, -1))
            assert sayac(q, w, k+104) == n-1
            assert sayac(q, w, k) == sayac(q, w, k+8) == toplam
            biletler = struct.iter_unpack('<Q', bellek(q, w, k+256, toplam*8))
            bilet_dogrula(biletler)
            if tarama:
                print('YUK_ILERLEME tamam', flush=True)


def tam_tur(imaj, hiz, gic, n, sabit=None):
    # D-892 yalnız süre aşımı, ilerleme ve ölçülmüş çekişme bir aradaysa
    # bir yeni tam tur verir. FIFO ve sayaç hataları doğrudan yükselir.
    cpular = sabit or tum_cpular()

    def mesgul():
        return cpu_mesgul(cpular)

    # QEMU kapalıyken bekleme payı bütün takımın bütçesinden düşer.
    from sure_takimi import ayir
    canlilik_karar(lambda: dene(imaj, hiz, gic, n, sabit), mesgul,
                   lambda: sessizi_bekle(mesgul, sure=ayir(12)),
                   yeniden_mi=lambda h: isinstance(h, KilitSuresi))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--asiri', action='store_true')
    ap.add_argument('--tur', type=int, default=20)
    v = ap.parse_args()
    if v.tur < 1:
        ap.error('Tur pozitif olmalı')
    with calisma_dizini(prefix='arm-kilit-derle-') as td:
        imaj = deney_derle(Path(td), 'arm_kilit_konuk.kem')
        if v.asiri:
            if hizlandirici() == 'kvm':
                mevcut = os.sched_getaffinity(0)
                secim = {8, 9} if {8, 9} <= mevcut else set(sorted(mevcut)[:2])
                if len(secim) != 2:
                    raise RuntimeError('Sekiz vCPU deneyi için iki host CPU gerekli')
                os.sched_setaffinity(0, secim)
                try:
                    for i in range(v.tur):
                        print(f'KVM aşırı abonelik {i+1}/{v.tur}, host CPU {sorted(secim)}', flush=True)
                        tam_tur(imaj, 'kvm', 3, 8, secim)
                finally:
                    os.sched_setaffinity(0, mevcut)
            else:
                print('TCG sayısal FIFO kapısı koşuyor. Fiziksel CPU bekleme ölçümü KVM gerektirir.')
                tam_tur(imaj, 'tcg', 2, 8)
        else:
            for hiz in ['tcg'] + (['kvm'] if hizlandirici() == 'kvm' else []):
                for n in (2,4,8):
                    tam_tur(imaj, hiz, 3 if hiz == 'kvm' else 2, n)
