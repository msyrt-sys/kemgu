"""Yalnız canlılık hatasını, kanıtlanan CPU çekişmesinden sonra yeniden ölçer."""
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from cpu_cekisme import ESIK, cpu_mesgul, sessizi_bekle, tum_cpular
from hizlandirici import sec


def yeniden_olc(dene, yeniden, tekrar_mi, *, hiz, olc=cpu_mesgul, sessiz=sessizi_bekle, yaz=print):
    try:
        return dene()
    except AssertionError as hata:
        if os.environ.get('KEMGU_YUK_TARAMASI') == '1' or not tekrar_mi(hata):
            raise
        # TCG için bir tam saniye, KVM için daha kısa bir CPU örneği al.
        aralik, pencere = (1.0, 25.0) if hiz == "tcg" else (0.25, 10.0)
        mesgul = lambda: olc(tum_cpular(), aralik)
        oran = mesgul()
        if oran < ESIK:
            raise
        yaz(f"Kâhin canlılık ölçümü: {hiz}, CPU={oran:.2f}; sessiz pencere bekleniyor.", flush=True)
        from sure_takimi import ayir
        if not sessiz(mesgul, sure=ayir(pencere), yerles=2):
            raise
        yaz(f"Kâhin canlılık ölçümü: {hiz}, aynı eşiklerle temiz konukta bir tekrar.", flush=True)
        return yeniden()


def x86_kos(kok, dene, tekrar_mi):
    def yeni_konuk():
        with TemporaryDirectory(prefix="yuk-tekrar-", dir=kok) as td:
            hedef = Path(td)
            shutil.copy2(kok / "k.elf", hedef / "k.elf")
            shutil.copytree(kok / "esp", hedef / "esp")
            return dene(hedef)

    return yeniden_olc(lambda: dene(kok), yeni_konuk, tekrar_mi, hiz=sec("x86_64"))
