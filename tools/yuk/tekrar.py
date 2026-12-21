"""Tek bir make kapısını N kez çalıştırıp sonuçları ve ilk üç hatayı saklar."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time

from uret import KOK, PROFILLER, deney, sinyal_kur


# Konuk kendi alt testinde atlamayı raporlayabilir (ör. düşük RAM).
# Dalga 48 gibi yalnız kapının atlanmasını başarısız say.
ATLAMA = re.compile(
    r"^[ \t]*(?:\([ \t]*)?(?:atland[ıi]\b|skipped\b|(?:qemu|ovmf|kvm)\b[^\n]*"
    r"\b(?:yok|bulunamad[ıi])\b[^\n]*\batland[ıi]\b)", re.I | re.M)


def kos(komut, log, son, cwd=None):
    with log.open("wb") as f:
        p = subprocess.Popen(komut, cwd=cwd, stdout=f, stderr=subprocess.STDOUT,
                             env={**os.environ, "KEMGU_YUK_TARAMASI": "1",
                                  "PYTHONDONTWRITEBYTECODE": "1", "LANGUAGE": "C"},
                             start_new_session=True)
        try:
            return p.wait(timeout=max(0, son - time.monotonic()))
        except subprocess.TimeoutExpired:
            return 124
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
                # Make erken çıksa da aynı grupta kalan QEMU'yu topla.
                try:
                    p.wait(2)
                except subprocess.TimeoutExpired:
                    pass
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                p.wait()


def tekrar(hedef, n, profil, tohum=74, sure=1180, *, cwd=None, kok=KOK):
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", hedef) or hedef.startswith("test_tumu"):
        raise ValueError("Tek kapı adı gerekli")
    if n < 1 or not 1 <= sure <= 1180:
        raise ValueError("Geçersiz tekrar sayısı veya süre")
    ana = kok / hedef
    ana.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(prefix=profil + "-", dir=ana))
    print(dizin, flush=True)
    turlar, tanilar = [], []
    for i in range(n):
        log = dizin / f"{i+1:04}.log"
        with deney(dizin, PROFILLER[profil], tohum+i, sure) as son:
            bas = time.monotonic()
            rc = kos(["make", hedef], log, son, cwd)
            saniye = round(time.monotonic() - bas, 3)
        metin = log.read_text(encoding="utf-8", errors="replace")
        atlama = bool(ATLAMA.search(metin))
        if rc or atlama:
            if len(tanilar) < 3:
                tani = dizin / f"tani-{i+1}"
                tani.mkdir()
                log = log.rename(tani / log.name)
                tanilar.append(dict(dizin=str(tani), kaynak=re.findall(r"Tanı dizini: (.+)", metin)))
        tur = dict(no=i+1, rc=rc, atlama=atlama, sn=saniye, log=str(log))
        turlar.append(tur)
        gecen = sum(t["rc"] == 0 and not t["atlama"] for t in turlar)
        rapor = dict(hedef=hedef, profil=profil, tohum=tohum, istenen=n, turlar=turlar,
                     gecen=gecen, oran=gecen / len(turlar), tanilar=tanilar)
        gecici = dizin / "sonuc.tmp"
        gecici.write_text(json.dumps(rapor, indent=2, ensure_ascii=False), encoding="utf-8")
        gecici.replace(dizin / "sonuc.json")
        print(f"{hedef} {profil} {gecen}/{i+1} rc={rc} atlama={atlama} {saniye}s", flush=True)
    return rapor


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("hedef")
    a.add_argument("--yuk", choices=PROFILLER, default="yok")
    a.add_argument("--n", type=int, required=True)
    a.add_argument("--tohum", type=int, default=74)
    a.add_argument("--sure", type=int, default=1180)
    a.add_argument("--ikiye-bol", nargs=2, metavar=("IYI", "KOTU"),
                   help="Git geçmişinde ilk kırmızı adayı ayrı kopyalarda ara")
    a.add_argument("--imza", help="İkiye bölmede her kırmızı günlükte aranacak hata metni")
    v = a.parse_args()
    if v.imza and not v.ikiye_bol:
        a.error("--imza yalnız --ikiye-bol ile kullanılır")
    sinyal_kur()

    def olc(dizin):
        return tekrar(v.hedef, v.n, v.yuk, v.tohum, v.sure, cwd=dizin)

    if v.ikiye_bol:
        from bol import ikiye_bol
        try:
            aday = ikiye_bol(*v.ikiye_bol, olc, imza=v.imza)
        except (ValueError, subprocess.CalledProcessError) as hata:
            a.error(str(hata))
        print("İlk kırmızı adayı", aday)
        return 0
    r = olc(None)
    return int(r["gecen"] != v.n)


if __name__ == "__main__":
    raise SystemExit(main())
