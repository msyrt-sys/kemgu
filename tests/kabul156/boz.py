"""Ölçerin kurallarını bellekte tek tek gevşet. Kaynağa ve önbelleğe yazma."""
import inspect
import unittest
from unittest.mock import patch

import kapi
from kapi import c_son, dil, dis

# İşlev, tekil eski ifade, derlenebilir bozuk ifade, bunu yakalaması gereken sınama.
BOZ = (
    (c_son.asimlar, "a * 100 > b * t", "False", kapi.Oran.test_dort_sert_sinir),
    (c_son.bildir, "return sorun", "return []", kapi.Oran.test_olcum_yolu),
    (c_son.karar, "t = 200", "t = 201", kapi.Oran.test_iki_kat),
    (c_son.oranlar, 'veri["makine"] != taban["makine"]', "False", kapi.Oran.test_yabanci_ve_eksik),
    (c_son.ozet, "n <= 0", "n < 0", kapi.Oran.test_yabanci_ve_eksik),
    (c_son.olculmedi, "for ad in MADDELER:", "for ad in MADDELER[:1]:", kapi.Oran.test_yerinde),
    (c_son.yerinde_olc, "if not asimlar(oranlar(veri)):", "if True:", kapi.Oran.test_yerinde),
    (c_son.karar, 'ad == "H0.3" and', "False and", kapi.Oran.test_yerinde),
    (c_son.yerinde_oranlar, 'c["derleyici"] != TABAN["derleyici"]', "False", kapi.Oran.test_yerinde_bozuk),
    (kapi.kanit.hata, "KIRMIZI.search(k.gunluk)", "None", kapi.Gunluk.test_gercek_kirmizi),
    (kapi.kanit.hata, "atlamalar(k.gunluk)", "None", kapi.Gunluk.test_atlama),
    (kapi.kanit.hata, "if m := KIRMIZI.search(k.gunluk):", "if m := re.search('(?i)hata|atlandi', k.gunluk):",
     kapi.Gunluk.test_yesil_sozcukler),
    (dil.envanter, "or (ornek and", "or (False and", kapi.Dil.test_dokuz_bag),
    (dil.envanter, 'hukum == "panik" and', "False and", kapi.Dil.test_dokuz_bag),
    (dil.aciklar, "acik.pop(ad, None)", "pass", kapi.Dil.test_g_durumu),
    (dil.aciklar, "if ad not in kapali or", "if True or", kapi.Dil.test_g_celiskisi),
    (dil.aciklar, 'gorevler[-1][1] += " " + s', "pass", kapi.Dil.test_g_bicimleri),
    (dil.sessiz, "SESSIZ.search(s)", "'SESSİZ YANLIŞ' in s", kapi.Dil.test_g_bicimleri),
    (dil.uyum, 'if ad in acik', 'if False', kapi.Dil.test_taslak),
    (dis.kayitlar, 'etiket != TABAN["derleyici"] or etiket != son["commit"]', "False", kapi.Dis.test_etiket),
    (dis.kayitlar, 'ad == "H1.14" and {', 'False and {', kapi.Dis.test_iki_ci),
    (dis.birlesmeler, 's["sonuc"] != "geçti"', "False", kapi.Dis.test_birlesme_araligi),
)


def sına(islev, eski, yeni, test):
    kaynak = inspect.getsource(islev)
    if eski == yeni or kaynak.count(eski) != 1:
        raise ValueError(f"Tekil bozma uygulanamadı {eski}")
    ad = islev.__name__
    ortam = {}
    exec(compile(kaynak.replace(eski, yeni), "<bozulan "+ad+">", "exec"), islev.__globals__, ortam)
    sonuc = unittest.TestResult()
    with patch.object(inspect.getmodule(islev), ad, ortam[ad]):
        sinif = getattr(kapi, test.__qualname__.split(".")[0])
        sinif(test.__name__).run(sonuc)
    if sonuc.errors or not sonuc.failures or sonuc.testsRun != 1:
        raise AssertionError(f"{ad}: beklenen sınama bozulmadı {sonuc.errors}")
    print(f"{ad} → {test.__qualname__} yakaladı")


if __name__ == "__main__":
    for bozma in BOZ:
        sına(*bozma)
    print(f"SABOTAJ156 OK {len(BOZ)}")
