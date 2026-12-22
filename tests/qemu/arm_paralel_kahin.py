"""Dalga 18'in aynı eleğini EL0 bölümüne bağla, host eleğiyle her PID'yi denetle."""
from cpu_cekisme import ESIK, OlcumDisi, cpu_mesgul, tum_cpular, yuk_taramasi
from pathlib import Path
from sure_takimi import kaydet
from statistics import median
import struct

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller
from smp_paralel_kahin import ADETLER, sekizde_birler


def asal_kodu():
    kaynak = Path('test/kullanici/paralel.kem').read_text(encoding='utf-8')
    elek = kaynak[:kaynak.index('işlev par_rakam')].replace('par_', 'kul_par_')
    heap = Path('runtime/kem_heap.kem').read_text(encoding='utf-8')
    ilk = heap.index('çıplak işlev memset(')
    son = heap.index('\n}', ilk) + 2
    return (heap[ilk:son]+'\n'+elek).replace('memset(', 'kul_par_memset(')


def hucre(img,sim,hiz,cpular,n,sekiz):
    with calisma_dizini(prefix='arm-asal-') as td:
        w = Path(td)
        with makine(w,img,Path('build/kem_user.elf'),cpular,hiz,3 if hiz=='kvm' else 2,
                    deney_parametresi=bytes([n])) as (q,p,seri):
            bekle('Asal programı',seri.read_bytes,lambda b:b'ARM ASAL SON' in b,sure=35,surec=p)
            q.call('stop')
            assert len(q.call('query-cpus-fast'))==cpular
            # [D-850] G26 değişmezi: süreç modelinde çekirdeğin kullanıcı bloğu (KMMU_L2[16] = 0x42000000) NON-GLOBAL
            # olmalı. Global kalırsa çekirdeğin bu bloğa erişimi her ASID'le eşleşen TLB girdisi kurar ve süreçler
            # KAP_OZEL'de ortak fiziksel sayfaya yazar (yük altında 4/300 yanlış elek; olasılıklı → yapısal denetim).
            l2_16, = struct.unpack('<Q', bellek(q,w,0x45001000+16*8,8))
            assert l2_16 & 2048, f'KMMU_L2[16] global kalmış: {l2_16:#x}'
            d = sayac(q,w,sim['kap_etkin'])
            frekans = sayac(q,w,sim['kap_asal_saat'])
            bas,son = struct.unpack('<2Q',bellek(q,w,d+96,16))
            assert son>bas and frekans>0
            sure = (son-bas)/frekans
            kayit = list(struct.iter_unpack('<20Q',bellek(q,w,d+4224,160*n)))
            sonuc = [r[5] for r in kayit]
            assert all(r[3]==4 and r[2]==0 and r[6]==r[1] for r in kayit)
            assert sonuc==[sum(sekiz[i*8//n:(i+1)*8//n]) for i in range(n)], sonuc
            print(f'ARM ASAL {hiz} vCPU={cpular} N={n} sn={sure:.6f} '
                  f'toplam={sum(sonuc)} parçalar={sonuc} maskeler={[r[4] for r in kayit]}',flush=True)
            return sure


def hizlanma(tek, dort, mesgul):
    oran = tek/dort
    print(f'ARM ASAL 4 süreç KVM hızlanma={oran:.3f} eşik=1.50', flush=True)
    if yuk_taramasi():
        print('YUK_ILERLEME', 'tamam' if oran > 1.50 else 'esik-disi', flush=True)
    else:
        if mesgul < ESIK and not oran > 1.50:
            raise OlcumDisi(oran)
        neden = f'CPU={mesgul:.2f}' if mesgul >= ESIK else ''
        kaydet('calistir_arm_smp_paralel', neden, f'{oran:.3f}')


def takim(img):
    sim = semboller(img.with_suffix('.elf'))
    sekiz = sekizde_birler()
    for hiz in ['tcg'] + (['kvm'] if hizlandirici()=='kvm' else []):
        olcum = {}
        yuk = []
        for c in ADETLER:
            for n in ADETLER:
                tekrar = 3 if hiz=='kvm' and c in (1,4) and n==4 else 1
                if tekrar > 1:
                    yuk.append(cpu_mesgul(tum_cpular(), 1.0))
                olcum[c,n] = median(hucre(img,sim,hiz,c,n,sekiz) for _ in range(tekrar))
                if tekrar > 1:
                    yuk.append(cpu_mesgul(tum_cpular(), 1.0))
        if hiz=='kvm':
            hizlanma(olcum[1,4], olcum[4,4], max(yuk))


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-asal-derle-') as td:
        img = deney_derle(Path(td),'arm_paralel_konuk.kem',asal_kodu())
        takim(img)
