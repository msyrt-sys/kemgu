"""QEMU kâhinlerindeki uyumaları ve en çok beş saniyelik açık sınırları listele."""
import ast
import csv
from pathlib import Path
import sys


KONUM = {"sleep": 0, "wait_for": 2, "wait": 0, "settimeout": 0, "join": 0,
         "result": 0, "al": 0, "communicate": 1}
UYKU = {
    "dalga37_openssh_qemu": "Yerel sunucunun hazır olma yoklaması",
    "dalga39_https_olcum": "Yerel sunucu açılış yoklaması",
    "dalga39_tls_qemu": "Yerel sunucu açılış yoklaması",
    "dalga41_bosta_qemu": "Boşta ölçüm örnek aralığı",
    "dalga36_vt_kahin": "tmux ekranı yoklaması",
    "ag_ntp_kahin": "NTP yanıt gecikmesi girdisi",
    "ag_saglamlik_tel": "Yeniden iletim için geciktirilen ACK",
    "arm_mcs_kahin": "Seri başarı ve sayaç yoklaması",
    "bekle": "Koşulun sonraki yoklaması",
    "dalga31_parola_kahin": "Kilit süresinin dolması",
    "dalga42_saglam_kahin": "Masaüstü giriş beklemesi veya olay aralığı",
    "dalga43_yuk": "Deney zaman çizelgesi",
    "dalga47_dayanik": "Dayanıklılık örnek aralığı",
}


def sabitler(kok):
    return {n.targets[0].id: n.value.value for n in kok.body
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
            and isinstance(n.value, ast.Constant)}


def kosul(dosya, dugum, ad):
    if ad == "sleep":
        return UYKU.get(dosya.stem, "Sabit bekleme")
    if ad in ("bekle", "kosul_bekle") and dugum.args:
        return ast.unparse(dugum.args[0])
    if ad == "wait_for" and len(dugum.args) > 1:
        return ast.unparse(dugum.args[1])
    if ad in ("settimeout", "create_connection", "HTTPConnection"):
        return "Yerel soket işlemi " + ast.unparse(dugum.func)
    if ad in ("komut", "uygulama_hucre") and dugum.args:
        return ast.unparse(dugum)[:125]
    if ad == "al":
        return "Gelen paket " + ast.unparse(dugum.func)
    if ad in ("run", "check_output"):
        return "Alt süreç " + ast.unparse(dugum.args[0])[:100]
    etiket = {"get": "Kuyruk verisi", "result": "İş sonucu", "join": "İşçi sonu",
              "wait": "Olay veya süreç sonu", "communicate": "Süreç çıktısı"}
    return etiket.get(ad, "Koşul") + " " + ast.unparse(dugum.func)


def tara(dosya, protokol):
    kok = ast.parse(dosya.read_text(encoding="utf-8"))
    sabit = {**protokol, **sabitler(kok)}
    islevler = sorted((n for n in ast.walk(kok) if isinstance(n, ast.FunctionDef)),
                      key=lambda n: n.end_lineno - n.lineno)
    for n in ast.walk(kok):
        if not isinstance(n, ast.Call):
            continue
        ad = ast.unparse(n.func).split(".")[-1]
        if ad in ("datetime", "timedelta", "time"):
            continue
        sure = next((k.value for k in n.keywords
                     if k.arg in ("timeout", "sure", "seconds", "okuma_suresi")), None)
        ix = KONUM.get(ad)
        if sure is None and ix is not None and len(n.args) > ix:
            sure = n.args[ix]
        if sure is None:
            continue
        deger = sure.value if isinstance(sure, ast.Constant) else sabit.get(ast.unparse(sure))
        if ad != "sleep" and (type(deger) not in (int, float) or not 0 < deger <= 5):
            continue
        islev = next((f.name for f in islevler if f.lineno <= n.lineno <= f.end_lineno), "ana")
        yield (dosya.as_posix(), n.lineno, islev, ad,
               ast.unparse(sure) if deger is None else str(deger), kosul(dosya, n, ad))


def main():
    protokol = sabitler(ast.parse(Path("tests/qemu/protokol_suresi.py").read_text(encoding="utf-8")))
    yaz = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    yaz.writerow(("dosya:satır", "işlev", "çağrı", "saniye", "beklenen"))
    for kok in ("tests/drivers", "tests/qemu"):
        for p in sorted(Path(kok).rglob("*.py")):
            for yol, no, *bilgi in sorted(tara(p, protokol)):
                yaz.writerow((f"{yol}:{no}", *bilgi))


if __name__ == "__main__":
    main()
