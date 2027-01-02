"""Kabuk komutlarının alt komutlarını kaynaktan çıkarıp kılavuz satırıyla karşılaştır.

Komutun argümanı dağıtıcıdan başlayarak izlenir: argümandan türeyen bir değerin karşılaştırıldığı her düz
sözcük alt komuttur. Kılavuzdaki açıklamada geçmeyen alt komut hatadır. Seçenekleri (`--sil`) secenekler.py sınar.
"""
from collections import defaultdict
from functools import cache
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "codex"))
from dalga27_yardim import tablo

KABUK = "test/ornekler/kem_os_x86_kabuk.kem"
ORTAK = "test/ornekler/kem_os_vfs_ortak.kem"
ISLEV = re.compile(r"^(?:genel )?işlev (\w+)\(([^)]*)\)[^{;]*\{", re.M)
SOZCUK = re.compile(r"[a-zçğıöşü][\w.-]*(?: [\w.-]+)*")
ESIT = re.compile(r"\b(?:bm_esit|metin_esit)\(")
# Argümanı yol, aygıt adı ya da çalıştırılacak komut satırı olarak okuyanlar. Buradaki sözcükler
# (`/ram`, `nvme`, `cat`) komutun kendi alt komutu değildir.
YARDIMCI = set("bm_esit kd_bas kd_kalan kd_bosluk kd_yol kd_mutlak kd_alt_yol kd_komut_yol kd_9p_yolu kv_parcalar "
               "kv_ag_ram kv_tum kd_disk_aygiti kd_bolum_esp kd_agac_oku kd_uzun_liste kd_fsck_dolas kd_df_satir "
               "kd_efi_ayar_degistir kd_dosya_sistemi_bagla kd_fk_bagla kd_yedek_ev kd_yedek_ac kd_yedek_yol kd_yedek_geri kd_konu_var kd_efi_ayar_gecerli kb_joker_sozcuk kb_calistir kb_zincir_yurut "
               "kb_tek_komut ks_komut ks_argv_komut ks_program_adi ks_esp_program ks_program_takma".split())
# Dağıtıcıya uğramayan komutların işleyicisi.
EK_KOK = {"ayarlar": ("kd_ayar_komut", "arg")}
# Ayrıntısı ayrı bir sayfada anlatılan komut. Kılavuz satırı o sayfanın adını da yazmalı.
SAYFA = {"ag": "KEMGU_OS_Ag.md"}
# Kaynakta var, komutun satırında yok; gerekçesiyle. Kullanılmayan satır hatadır.
MUAF = {
    "geri_yukle": ("gunluk haftalik iptal usb", "ortak işleyici; yalnız yedek_zamanla kullanır"),
    "yedek_liste": ("gunluk haftalik iptal usb", "ortak işleyici; yalnız yedek_zamanla kullanır"),
    "yedekle": ("gunluk haftalik iptal usb", "ortak işleyici; yalnız yedek_zamanla kullanır"),
    "yedek_zamanla": ("usb", "hedef yolun aygıt adı"),
    "zip": ("ac liste olustur", "arşiv işleyicisini içeriden çağırır"),
    "unzip": ("ac liste olustur", "arşiv işleyicisini içeriden çağırır"),
    "base64": ("md5 sha256", "ortak işleyici; yalnız ozet kullanır"),
    "ozet": ("coz kodla çöz", "ortak işleyici; yalnız base64 kullanır"),
    "kur": ("nvme sata", "aygıt türü; kılavuz nvmeN ve sataN yazar"),
}


def oku(ad):
    return Path(ad).read_text(encoding="utf-8")


def kapanis(s, i):
    """`s[i]` açılışının eşini bul; dizgi içindeki ayraçları sayma."""
    derinlik, tirnak = 0, False
    for j in range(i, len(s)):
        c = s[j]
        if c == '"':
            tirnak = not tirnak
        elif not tirnak and c in "([{":
            derinlik += 1
        elif not tirnak and c in ")]}":
            derinlik -= 1
            if not derinlik:
                return j
    raise ValueError("Kapanmayan ayraç")


def argumanlar(s, i):
    son = kapanis(s, i)
    parca, bas = [], i + 1
    derinlik, tirnak = 0, False
    for j in range(i + 1, son):
        c = s[j]
        if c == '"':
            tirnak = not tirnak
        elif tirnak:
            continue
        elif c in "([{":
            derinlik += 1
        elif c in ")]}":
            derinlik -= 1
        elif c == "," and not derinlik:
            parca.append(s[bas:j])
            bas = j + 1
    return [*parca, s[bas:son]]


def gecer(ifade, adlar):
    ifade = re.sub(r'"[^"]*"', "", ifade)
    return any(re.search(rf"(?<![\w.]){a}(?!\w)", ifade) for a in adlar)


def turet(govde, adlar):
    """Argümandan atama, `eşleş` ve `için` ile türeyen adları ekle."""
    adlar = set(adlar)
    while True:
        yeni = {m[1] for m in re.finditer(r"(?<![\w.])(\w+)(?:: [^=;{}]+?)?\s*=(?!=)([^;{}]+);", govde) if gecer(m[2], adlar)}
        yeni |= {m[2] for m in re.finditer(
            r"eşleş ([^{]+)\{\s*(?:hata\(\w+\)\s*=>\s*\{[^{}]*\}\s*)?tamam\((\w+)\)", govde) if gecer(m[1], adlar)}
        yeni |= {m[1] for m in re.finditer(r"için (\w+): ([^{]+)\{", govde) if gecer(m[2], adlar)}
        if yeni <= adlar:
            return adlar
        adlar |= yeni


class Kaynak:
    def __init__(self, kabuk, ortak):
        self.kabuk = kabuk
        self.islev = {m[1]: ([p.split(":")[0].strip() for p in m[2].split(",")], s[m.end():kapanis(s, m.end() - 1)])
                      for s in (ortak, kabuk) for m in ISLEV.finditer(s)}

    def gez(self, govde, adlar, gorulen, sonuc):
        adlar = turet(govde, adlar)
        for m in ESIT.finditer(govde):
            sol, *sag = argumanlar(govde, m.end() - 1)
            sabit = re.fullmatch(r'\s*"([^"]*)"\s*', sag[0]) if len(sag) == 1 else None
            if sabit and SOZCUK.fullmatch(sabit[1].strip()) and gecer(sol, adlar):
                sonuc.add(sabit[1].strip())
        for m in re.finditer(r"\b(\w+)\(", govde):
            if m[1] not in self.islev or m[1] in YARDIMCI:
                continue
            par, ic = self.islev[m[1]]
            gecen = frozenset(p for p, a in zip(par, argumanlar(govde, m.end() - 1)) if gecer(a, adlar))
            if gecen and (m[1], gecen) not in gorulen:
                gorulen.add((m[1], gecen))
                self.gez(ic, gecen, gorulen, sonuc)

    def alt_komutlar(self):
        sonuc = defaultdict(set)
        dagitim = self.islev["kb_tek_komut"][1]
        for m in re.finditer(r'eğer ([^{;]*bm_esit\(cmd,"[^{;]*)\{', dagitim):
            govde = m[1] + dagitim[m.end() - 1:kapanis(dagitim, m.end() - 1) + 1]
            for ad in re.findall(r'(?<!değil )bm_esit\(cmd,"([^"]+)"\)', m[1]):
                self.gez(govde, {"arg"}, set(), sonuc[ad])
        for ad, (islev, par) in EK_KOK.items():
            self.gez(self.islev[islev][1], {par}, set(), sonuc[ad])
        # Ana döngü tam satırı ya da satırın başını karşılaştırır: `ekran ozet`, `konsol ara `.
        for s in re.findall(r'bm_esit\((?:emir|metin_kes\(emir,0,\d+\)),"([^" ]+ [^"]+)"\)', self.kabuk):
            ad, _, alt = s.strip().partition(" ")
            sonuc[ad].add(alt)
        bos = [ad for ad in ("ag", "ayna", "rota", "kur", "ayarlar", "kullanici", "ekran") if not sonuc[ad]]
        if bos:
            raise ValueError(f"Alt komutlar çıkarılamadı: {bos}")
        return {ad: s for ad, s in sonuc.items() if s}


@cache
def kaynak():
    return Kaynak(oku(KABUK), oku(ORTAK)).alt_komutlar()


def denetle(satirlar=None, alt=None, sayfa=oku):
    satirlar = dict(tablo()) if satirlar is None else satirlar
    alt = kaynak() if alt is None else alt
    hatalar, adet = [], 0
    for ad, sozler in sorted(alt.items()):
        metin = satirlar.get(ad, "")
        if ad in SAYFA:
            if SAYFA[ad] not in metin:
                hatalar.append(f"{ad}: satırda {SAYFA[ad]} adı yok")
            metin += sayfa("belgeler/" + SAYFA[ad])
        gecen = set(re.findall(r"[\w.-]+", metin)) | {s.strip(".") for s in re.findall(r"[\w.-]+", metin)}
        if ad in SAYFA:
            # Uzun sayfada sözcüğün kendisi yetmez; `ag tcp profil` gibi komutuyla birlikte yazılmalı.
            eksik = {s for s in sozler if not re.search(rf"\b{ad} (?:\w+ )?{s}\b", metin)}
        else:
            eksik = {s for s in sozler if not set(s.split()) <= gecen}
        muaf = set(MUAF.get(ad, ("",))[0].split())
        if eksik - muaf:
            hatalar.append(f"{ad}: kılavuzda olmayan alt komut {sorted(eksik - muaf)}")
        if muaf - eksik:
            hatalar.append(f"{ad}: bayat muafiyet {sorted(muaf - eksik)}")
        adet += len(sozler)
    if MUAF.keys() - alt.keys():
        hatalar.append(f"Muaf komutun alt komutu yok: {sorted(MUAF.keys() - alt.keys())}")
    if hatalar:
        raise ValueError("\n".join(hatalar))
    return len(alt), adet


if __name__ == "__main__":
    print("Alt komut: %d komutta %d sözcük kılavuzda" % denetle())
