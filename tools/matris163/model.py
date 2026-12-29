"""DT kurallarıyla Kartezyen çarpım. Bu modül derleyiciye başvurmaz."""

import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

VERI = Path("tests/matris163")
TANIM = Path("belgeler/dil/KEMGU_Dil_Tanimi_1.0.md")
SAYI = {"tam8", "tam32", "tam64", "dtam8", "dtam64", "kesirli32", "kesirli64"}
SKALER = SAYI | {"mantıksal", "karakter"}
YAPI = {"üçlü", "kutu"}
BOYUT = {"yer": 19, "tip": 16, "işlem": 18}
# Bir üretici eksik kalsa da boş olmayan eski matris tek başına geçmesin.
AILE_BOYUT = {"yazma": 177, "geçici": 6, "bağlam": 8 * 6 * 6, "sıra": 2 * (6 + 12)}


@dataclass(frozen=True)
class Durum:
    yer: str
    tip: str
    islem: str
    tur: str
    ilk: object
    yeni: object
    kurallar: str
    tani: str
    neden: str
    ek: bool = False
    alan_kopyasi: bool = False
    aile: str = ""

    @property
    def ad(self):
        return ("ek/" if self.ek else "") + f"{self.yer}/{self.tip}/{self.islem}"

    @property
    def sinif(self):
        if self.tani:
            return "geçersiz"
        return "belirsiz" if self.neden else "geçerli"


def karar(y, t, i):
    # Önce yerin kendisi. Geçersiz küreselin sonraki işlemi belirleyici olamaz.
    if y == "küresel" and t not in SKALER:
        return "E011", "skaler olmayan küresel", "DT-BEL-004"
    if y == "generic":
        if i == "yöntem":
            return "T007", "sınırsız T alıcısı", "DT-TIP-006"
        if i in {"alan_yaz", "olarak", "büyüt", "ve", "veya"}:
            return "", "sınırsız T için bu işlem tanımlanmamış", "DT-TIP-013"
    if i == "alan_yaz" and t not in YAPI:
        return "T007", "alanı olmayan tip", "DT-TIP-004"
    if i in {"ata", "kopya", "alan_yaz"}:
        if y in {"başvuru", "çift"}:
            return "T022", "salt okunur başvuru", "DT-BEL-001"
        if y in {"dönüş", "modül"}:
            return "T022", "geçici hedef", "DT-SOZDIZIM-001"
        if y in {"parametre", "yük", "iç_yük", "tur", "yakalama", "lambda", "generic", "alıcı"}:
            return "", "bağlamanın yazılabilirliği belirtilmiyor", "DT-SOZDIZIM-001"
        if y == "öğe_alanı" or (y == "öğe" and i == "alan_yaz"):
            return "", "dizi öğesinin alanına yazma belirtilmiyor", "DT-BEL-001"
    if i in {"eşit", "farklı"} and t not in SKALER | {"metin"}:
        return "T053", "eşitliği olmayan tip", "DT-TIP-013"
    if i in {"aritmetik", "sırala"} and t not in SAYI:
        if t == "karakter":
            return "", "karakterin sayı işlemlerine katılımı açık değil", "DT-TIP-002"
        return "T003", "sayı gerektiren işlem", "DT-TIP-013"
    if i == "olarak" and t not in SAYI | {"karakter"}:
        return "E002", "tam32 dönüşümü yok", "DT-TIP-003"
    if i in {"ve", "veya"} and t != "mantıksal":
        return "T004", "mantıksal olmayan işlenen", "DT-TIP-002"
    if i == "büyüt":
        if t != "dizi":
            return "T001", "dizi olmayan ilk argüman", "DT-YER-001"
        if y in {"başvuru", "çift"}:
            return "T022", "salt okunur dizi", "DT-BEL-001"
    return "", "", ""


def matris(dosya=VERI / "eksenler.json"):
    veri = json.loads(dosya.read_text(encoding="utf-8"))
    if veri.keys() != BOYUT.keys():
        raise ValueError("eksik eksen")
    if not all(veri.values()):
        raise ValueError("sıfır birleşim")
    for ad, sayi in BOYUT.items():
        if len(veri[ad]) != sayi:
            raise ValueError(f"eksik eksen öğesi: {ad}")
    tanim = set(re.findall(r"^### (DT-\S+)", TANIM.read_text(encoding="utf-8"), re.M))
    durumlar = []
    for y, t, i in product(veri["yer"], veri["tip"], veri["işlem"]):
        tur, ilk_kural, ilk, yeni = veri["tip"][t]
        tani, neden, ek = karar(y, t, i)
        kurallar = dict.fromkeys([veri["yer"][y], ilk_kural, veri["işlem"][i], ek])
        kurallar.pop("", None)
        if not tanim.issuperset(kurallar):
            raise ValueError(f"bilinmeyen DT: {kurallar.keys() - tanim}")
        durumlar.append(Durum(y, t, i, tur, ilk, yeni, ",".join(kurallar), tani, neden))
    for ad, uretici in aileler().items():
        for d in uretici.durumlar(veri["tip"]):
            if d.aile != ad or not tanim.issuperset(d.kurallar.split(",")):
                raise ValueError(f"bilinmeyen aile veya DT: {d}")
            durumlar.append(d)
    sayilar = Counter(d.aile for d in durumlar if d.aile)
    if sayilar != AILE_BOYUT:
        raise ValueError(f"eksik aile veya birleşim: {sayilar}")
    if len({d.ad for d in durumlar}) != len(durumlar):
        raise ValueError("yinelenen birleşim")
    return durumlar


def aileler():
    import baglam
    import gecici
    import sira
    import yollar
    return {"yazma": yollar, "geçici": gecici, "bağlam": baglam, "sıra": sira}


if __name__ == "__main__":
    print(Counter(d.sinif for d in matris()))
