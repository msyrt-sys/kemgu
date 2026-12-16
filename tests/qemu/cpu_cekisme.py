"""[D-892] G34: sabitlenmiş host CPU'larında çekişme ölçüsü ve CANLILIK kararı.

`calistir_arm_smp_asiri` sekiz vCPU'yu iki host CPU'suna sabitler; -j10 takımda başka kapılar da
o CPU'larda koşunca kilit turu 20 sn sınırına takılıyordu (sayaç 15233/16384, kayıp 0: doğruluk
değil İLERLEME). D-794 deseni: çekişme altındaki zaman aşımı KARAR SAYILMAZ — sessizlik beklenir,
tur tekrarlanır ve kararı o koşu verir. Sessiz ortamda zaman aşımı hemen kırmızıdır (gerçek bir
kilitlenme maskelenmez); doğruluk denetimleri (bilet sırası, kayıp) hiç gevşemez.
"""
import os
import time

ESIK = 0.25     # sabitlenmiş CPU'ların ortalama meşguliyeti bunun üstündeyse "çekişme var"


def _stat(proc_stat='/proc/stat'):
    sonuc = {}
    try:
        with open(proc_stat, encoding='ascii') as f:
            for satir in f:
                p = satir.split()
                if p and p[0].startswith('cpu') and p[0] != 'cpu':
                    v = [int(x) for x in p[1:]]
                    bos = v[3] + (v[4] if len(v) > 4 else 0)   # idle + iowait
                    sonuc[int(p[0][3:])] = (sum(v), bos)
    except OSError:
        return {}
    return sonuc


def cpu_mesgul(cpular, aralik=2.0, *, stat=_stat, uyku=time.sleep):
    """`cpular`ın `aralik` sn içindeki ortalama meşguliyeti (0..1). /proc yoksa 0 (çekişme bilinemez)."""
    a = stat()
    uyku(aralik)
    b = stat()
    oranlar = []
    for c in cpular:
        if c in a and c in b:
            top = b[c][0] - a[c][0]
            bos = b[c][1] - a[c][1]
            if top > 0:
                oranlar.append(1.0 - bos / top)
    return sum(oranlar) / len(oranlar) if oranlar else 0.0


def sessizi_bekle(mesgul, sure=600.0, *, esik=ESIK, yerles=3, saat=time.monotonic):
    """`mesgul()` art arda `yerles` ölçüm boyunca eşiğin altında kalana dek bekle; süre dolarsa False."""
    son = saat() + sure
    ardisik = 0
    while saat() < son:
        if mesgul() < esik:
            ardisik += 1
            if ardisik >= yerles:
                return True
        else:
            ardisik = 0
    return False


class OlcumDisi(AssertionError):
    """[D-895] G37: saf ÖLÇÜM bandı/eşiği ihlali (oran, hızlanma) — doğruluk iddiası DEĞİL. Yük altında ölçüm
    anlamsızdır; çekişme varsa sessizlikte yeniden ölçülür. Zaman aşımları bu sınıfa girmez (yük altında ortaya
    çıkan gerçek sürücü/yığın kusuru olabilirler — gizlenmemeli)."""


def olcum_disi_mi(hata):
    return isinstance(hata, OlcumDisi)


def tum_cpular():
    """Sabitleme yapmayan kapılar için: süreç tarafından kullanılabilen tüm CPU'lar."""
    try:
        return sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        return list(range(os.cpu_count() or 1))


def zaman_asimi_mi(hata):
    """`bekle.bekle` zaman aşımı mı (canlılık), yoksa doğruluk iddiası mı?"""
    return isinstance(hata, AssertionError) and ' sn sınırı' in str(hata)


def yuk_taramasi():
    return os.environ.get('KEMGU_YUK_TARAMASI') == '1'


def canlilik_karar(dene, mesgul, bekle, *, esik=ESIK, yaz=print, yeniden_mi=zaman_asimi_mi):
    """`dene()` `yeniden_mi` sınıfında bir hata verirse (varsayılan: zaman aşımı; [D-895] ölçüm kapıları için
    `olcum_disi_mi`): çekişme yoksa hata aynen yükselir; varsa sessizlik beklenip BİR kez tekrarlanır ve kararı
    o koşu verir. Sınıf dışı (doğruluk) hatalar hiç yakalanmaz."""
    try:
        dene()
        return
    except AssertionError as h:
        if yuk_taramasi() or not yeniden_mi(h):
            raise
        tur = 'zaman aşımı' if zaman_asimi_mi(h) else 'ölçüm bandı dışı'
        m = mesgul()
        if m < esik:
            yaz(f'CANLILIK {tur} ve çekişme yok (meşgul={m:.2f}) -> kırmızı', flush=True)
            raise
        yaz(f'CANLILIK {tur} çekişme altında (meşgul={m:.2f}) -> sessizlik bekleniyor', flush=True)
    sessiz = bekle()
    yaz(f'CANLILIK yeniden koşu ({"sessiz" if sessiz else "sessizlik SAĞLANAMADI"})', flush=True)
    dene()
