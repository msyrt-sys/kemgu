"""Ölçümlü make dökümünü oku. Zaman birimi saniyedir."""
import argparse
import sys
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kosucu'))
from kabul import BELLEK_TAVANI, TOPLAM, agirliklar, agirlikli_kapasite, istek, oncelik_suresi
from bellek import tablo_oku
from make_tarifleri import onkosul_agaci, tarifleri_oku


@dataclass(frozen=True)
class Kayit:
    ad: str
    bas: float
    son: float
    kod: int

    @property
    def sure(self):
        return self.son - self.bas


def oku(yol):
    kayitlar = []
    for no, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        # Koşucunun dosya listesini yalnız ilk ölçümden önce kabul et.
        if not satir or ("\t" not in satir and not kayitlar and
                         satir.startswith(("/", "-rw"))):
            continue
        try:
            ad, bas, son, kod, *ek = satir.split("\t")
            k = Kayit(ad, float(bas), float(son), int(kod))
            if (not ad.strip() or not all(map(isfinite, (k.bas, k.son, k.sure))) or k.bas > k.son
                    or not 0 <= k.kod <= 255 or len(ek) > 1):
                raise ValueError
        except ValueError as hata:
            raise ValueError(f"{yol}:{no} geçersiz zaman kaydı") from hata
        kayitlar.append(k)
    if not kayitlar:
        raise ValueError("Zaman kaydı yok")
    return kayitlar


def en_uzun(kayitlar, adet=40):
    # Bir kapının birden çok tarif satırı olabilir. Tek satırın süresine
    # göre sırala, aynı kapıyı iki kez seçme.
    sirali = sorted(kayitlar, key=lambda k: k.sure, reverse=True)
    tek = {}
    for k in sirali:
        tek.setdefault(k.ad, k)
    return list(tek.values())[:adet]


KOK = Path(__file__).resolve().parents[2]
SERI = 'calistir_x86_surucu_seri'
ARM = 'calistir_kem_os_arm'
# Önceki tariflerin komut sırası. Zaman günlüğü bitişe göre yazılır.
PARCALAR = {
    'calistir_surum143': ('surum143_kurtarma', 'surum143_prova'),
    'calistir_masa141': ('masa141_tus_arm', 'masa141_tus_x86', 'masa141_masa', 'masa141_ekran'),
    'calistir_seri_qmp': ('seri182_aygit',),
}


def benzet(sureler, on, kaynak, j, tavan, *, yuva_tut=False, oncelik=None):
    """Hazır uzun iş önce. Eşzamanlı bitenlerin bütün paylarını birlikte bırak."""
    if j <= 0 or tavan <= 0 or any(not isfinite(sn) or sn < 0 for sn in sureler.values()):
        raise ValueError("Geçersiz iş sayısı veya süre")
    for ad in sureler:
        pay, mib = kaynak[ad]
        if not 0 < pay <= TOPLAM or not 0 <= mib <= tavan:
            raise ValueError(f"{ad} havuza sığmıyor")
    def sira(ad):
        if oncelik is not None:
            return oncelik[ad]
        return kaynak[ad][0] == TOPLAM, -oncelik_suresi(sureler[ad], kaynak[ad], j, tavan), ad

    kalan = sorted(sureler, key=sira)
    biten, etkin, kuyruk = set(), {}, []
    an = 0
    while kalan or etkin or kuyruk:
        # Make önce kabuğu açarsa kapının kotayı beklemesi de bir iş
        # yuvası tutar. Bu senaryoda kuyruğa alınan iş geri atılmaz.
        for ad in kalan.copy():
            if yuva_tut and len(kuyruk) + len(etkin) >= j:
                break
            if on[ad] <= biten:
                kuyruk.append(ad)
                kalan.remove(ad)
        kuyruk.sort(key=sira)
        pay = TOPLAM - sum(kaynak[k][0] for k in etkin)
        mib = tavan - sum(kaynak[k][1] for k in etkin)
        for ad in kuyruk.copy():
            if len(etkin) == j:
                break
            p, b = kaynak[ad]
            if p <= pay and b <= mib:
                etkin[ad] = an + sureler[ad]
                kuyruk.remove(ad)
                pay -= p
                mib -= b
        if not etkin:
            raise ValueError(f"Döngü veya eksik önkoşul: {kalan}")
        an = min(etkin.values())
        for ad in list(etkin):
            if etkin[ad] == an:
                del etkin[ad]
                biten.add(ad)
    return an


def seri_parcala(kayitlar, ust, plan, alt):
    """Alt make'in aynı zamanda koşan başka şemsiyelerini dışarıda tut."""
    parcalar = onkosul_agaci(alt, 'calistir_seri_qmp') - onkosul_agaci(alt, ARM)
    adlar = {k for k in parcalar if alt[k].komut and
             (k.startswith('calistir_') or k.startswith(('masa141_', 'surum143_', 'seri182_')))}
    sureler = {}
    ic = [k for k in kayitlar if ust.bas <= k.bas and k.son <= ust.son]
    for eski, yeni in PARCALAR.items():
        satirlar = sorted((k for k in ic if k.ad == eski), key=lambda k: k.bas)
        if satirlar:
            if len(satirlar) != len(yeni) or any(k.ad in yeni for k in ic):
                raise ValueError(f"{eski} satır sayısı veya parça adları tutarsız")
            sureler.update(zip(yeni, (k.sure for k in satirlar), strict=True))
    for ad in adlar - sureler.keys():
        ornek = [k.sure for k in ic if k.ad == ad]
        if ornek:
            sureler[ad] = sum(ornek)
        elif ad in ('calistir_hizos173', 'calistir_hiz176'):
            sureler[ad] = plan[ad][2]
        else:
            raise ValueError(f"Seri parça dökümde yok: {ad}")
    return sureler


def model(kayitlar):
    g = tarifleri_oku(KOK)
    alt = tarifleri_oku(KOK, 'Makefile', 'tests/drivers/Makefile.drivers')
    plan, bellek = agirliklar(), tablo_oku()
    kokler = onkosul_agaci(g, 'test_tumu')
    sureler = {}
    for k in kayitlar:
        if k.ad in kokler:
            sureler[k.ad] = sureler.get(k.ad, 0) + k.sure
    semsiye = [k for k in kayitlar if k.ad == SERI]
    if len(semsiye) != 1 or ARM not in sureler:
        raise ValueError("Tek koşumluk seri şemsiye ile ARM kaydı gerekli")
    ust = semsiye[0]
    parcalar = seri_parcala(kayitlar, ust, plan, alt)
    # Dalga 182 öncesi kaynak dökümde ARM tarifleri üç kez yazıldı. İşlem
    # kimliği yok, çakışan zaman aralıklarından tekil üretici seçilemez.
    if any(k.ad == 'calistir_masa141' for k in kayitlar):
        if sum(k.ad == ARM for k in kayitlar) != 3 * 192:
            raise ValueError("Eski dökümde 3 × 192 ARM satırı bekleniyor")
        sureler[ARM] /= 3
    # Şemsiyenin işi çocuklarına dağıtıldı. Bitiş düğümü sıfır süreli.
    sureler[SERI] = 0
    sureler.update(parcalar)
    tohum = []
    for ad in sorted(kokler - sureler.keys()):
        if g[ad].komut and ad in plan:
            sureler[ad] = plan[ad][2]
            tohum.append(ad)
    eksik = sorted(ad for ad in kokler - sureler.keys() if ad.startswith('calistir_') and g[ad].komut)
    on = {ad: (onkosul_agaci(g, ad) & sureler.keys()) - {ad} for ad in sureler}
    for ad in parcalar:
        on[ad] = on[SERI] | ((onkosul_agaci(alt, ad) & parcalar.keys()) - {ad})
    on[SERI] = set(parcalar)
    kaynak = {ad: istek(ad, plan, bellek) for ad in sureler}
    print(f"{len(sureler)} iş, {len(parcalar)} seri parça, toplam {sum(sureler.values()):.2f} sn")
    print("Tohumla eklenen kökler:", *tohum)
    if eksik:
        print("Süre verisi olmayan kapılar (hesap dışında):", *eksik)
    print("Benzetim, kaynak payıyla ağırlıklandırılmış uzun işler önce")
    for j in (4, 6, 8):
        tavan = agirlikli_kapasite(BELLEK_TAVANI)
        sn = benzet(sureler, on, kaynak, j, tavan)
        dolu = benzet(sureler, on, kaynak, j, tavan, yuva_tut=True)
        print(f"J={j} {sn:.2f} sn ({sn/60:.2f} dk), kota bekleyen yuva tutarsa "
              f"{dolu:.2f} sn ({dolu/60:.2f} dk), hedef 35 dk")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dokum", type=Path)
    p.add_argument("--benzet", action="store_true", help="12 pay, 16 GiB, 4/6/8 make işi")
    a = p.parse_args()
    try:
        kayitlar = oku(a.dokum)
    except (ValueError, OSError) as hata:
        p.error(str(hata))
    print(f"{len(kayitlar)} kayıt, {sum(k.kod != 0 for k in kayitlar)} başarısız, "
          f"duvar {max(k.son for k in kayitlar)-min(k.bas for k in kayitlar):.2f} sn")
    if a.benzet:
        try:
            model(kayitlar)
        except (ValueError, OSError) as hata:
            p.error(str(hata))
        return
    for k in en_uzun(kayitlar):
        print(f"{k.ad}\t{k.sure:.3f}\t{k.kod}")


if __name__ == "__main__":
    main()
