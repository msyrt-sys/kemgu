"""Make koşumu boyunca Linux işlemci sayaçlarını beş saniyede bir kaydeder."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Event, Thread
from tempfile import TemporaryDirectory
from time import monotonic

from bellek import tablo_oku
from kabul import agirlikli_kapasite, agirliklar, istek, kapasite, havuz_ortami
from kaynak import QEMU_YOK, konak, saglik, sagligi_yaz, yerel_is_sayisi


def make_is_sayisi(makeflags):
    isler = re.search(r"(?:^|\s)-j\s*(\d+)\b", makeflags)
    return int(isler[1]) if isler else 1


def kaynaklari_yaz(cikti, is_sayisi, kaynaklar=None):
    if kaynaklar is None:
        if Path("/proc/meminfo").is_file():
            cpu, mib = konak()
        else:
            cpu, mib = os.cpu_count() or 1, None
        kaynaklar = {"cpu": cpu, "kullanilabilir_mib": mib}
    kaynaklar = {**kaynaklar, "is": is_sayisi}
    (cikti / "kaynaklar.json").write_text(json.dumps(kaynaklar) + "\n", encoding="utf-8")
    return kaynaklar


@contextmanager
def cpu_ornekleme(yol, proc=Path("/proc/stat"), aralik=5):
    """İlk ve son örnek kısa koşumları da kapsar."""
    if not proc.is_file():
        yield
        return
    dur = Event()
    hatalar = []
    with yol.open("w", encoding="ascii", buffering=1) as log:
        def ornekle():
            try:
                with proc.open(encoding="ascii") as kaynak:
                    satir = kaynak.readline()
                if not satir.startswith("cpu "):
                    raise ValueError(f"{proc}: toplam CPU satırı eksik")
                log.write(f"{monotonic():.6f}\n{satir}")
            except (OSError, ValueError) as hata:
                hatalar.append(hata)
                dur.set()

        def dongu():
            while not dur.wait(aralik):
                ornekle()

        ornekle()
        isci = Thread(target=dongu)
        isci.start()
        try:
            yield
        finally:
            dur.set()
            isci.join()
            ornekle()
            if hatalar:
                raise hatalar[0]


def cpu_ozeti(yol):
    """Konuk sayaçları user/nice içinde bulunur, ayrıca toplanmaz."""
    satirlar = yol.read_text(encoding="ascii").splitlines()
    if len(satirlar) < 4 or len(satirlar) % 2:
        raise ValueError(f"{yol}: CPU örneği eksik")
    onceki = None
    toplam = bos = 0
    for zaman, satir in zip(satirlar[::2], satirlar[1::2], strict=True):
        alanlar = satir.split()
        if len(alanlar) < 9 or alanlar[0] != "cpu":
            raise ValueError(f"{yol}: bozuk CPU örneği")
        simdi = float(zaman)
        sayaclar = tuple(map(int, alanlar[1:9]))
        if onceki is None:
            bas = simdi
        else:
            if simdi < onceki[0]:
                raise ValueError(f"{yol}: CPU zaman damgası geriledi")
            farklar = [yeni - eski for eski, yeni in zip(onceki[1], sayaclar, strict=True)]
            # Linux iowait sayacı çok çekirdekte bazen gerileyebilir.
            farklar[4] = max(0, farklar[4])
            if min(farklar) < 0:
                raise ValueError(f"{yol}: CPU sayacı geriledi")
            toplam += sum(farklar)
            bos += farklar[3] + farklar[4]
        onceki = simdi, sayaclar
    aralik = simdi - bas
    return (100 * (toplam - bos) / toplam, aralik * bos / toplam, aralik) if toplam else (None, None, aralik)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cikti", type=Path)
    p.add_argument("komut", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if not a.komut:
        p.error("ölçülecek komut gerekli")
    a.cikti.mkdir(parents=True, exist_ok=True)
    ortam = os.environ.copy()
    istenen = make_is_sayisi(ortam.get("MAKEFLAGS", ""))
    is_sayisi = yerel_is_sayisi(istenen, Path.cwd())
    agirlikli = "test_tumu" in a.komut and sys.platform.startswith("linux")
    bilgi = None
    try:
        if Path("/proc/meminfo").is_file():
            bilgi = saglik(a.cikti)
            sagligi_yaz(a.cikti / "saglik.json", "yerel", bilgi)
            bellek = tablo_oku()
            if agirlikli:
                plan = agirliklar()
                gereken = max(istek(k, plan, bellek)[1] for k in plan.keys() | bellek.keys())
                tavan = agirlikli_kapasite(bilgi["kullanilabilir_mib"])
            else:
                gereken = max(bellek.values())
                tavan = kapasite(bilgi["kullanilabilir_mib"], is_sayisi)
            # QEMU yoksa konuk açılmaz; konuk havuzu denetimi anlamsızdır.
            qemu_var = bilgi["araclar"].get("qemu-system-x86_64") != QEMU_YOK
            if qemu_var and tavan < gereken:
                raise ValueError(f"konuk havuzu {tavan} MiB, en büyük kapı {gereken} MiB gerektiriyor")
    except (OSError, ValueError) as hata:
        p.exit(2, f"Yerel takım sağlık denetimi: {hata}\n")
    kaynaklar = kaynaklari_yaz(a.cikti, is_sayisi, None if bilgi is None else
                              {ad: bilgi[ad] for ad in ("cpu", "kullanilabilir_mib")})
    komut = a.komut
    if is_sayisi < istenen:
        komut = [komut[0], f"-j{is_sayisi}", *komut[1:]]
        # Yeni make, açık iş sayısıyla kendi iş sunucusunu kurar.
        for ad in ("MAKEFLAGS", "GNUMAKEFLAGS", "MFLAGS"):
            if ad in ortam:
                secenekler, ayirac, degiskenler = ortam[ad].partition(" -- ")
                ortam[ad] = re.sub(r"(?:^|\s)--jobserver-(?:auth|fds)=\S+", "", secenekler) + ayirac + degiskenler
    bas = monotonic()
    with TemporaryDirectory(prefix="bellek-", dir=a.cikti) as td, cpu_ornekleme(a.cikti / "cpu.procstat"):
        env = {**ortam, **havuz_ortami(Path(td) / "havuz", kaynaklar, agirlikli=agirlikli)}
        acilis = Path(td) / "acilis"
        acilis.mkdir()
        env["KEMGU_ACILIS_RAPORU"] = str(acilis.resolve())
        if "test_tumu" in komut:
            # Sıralı kökler test_tumu hedefinden önce ve doğrudan çağrılır.
            # Hedefe özel export bu çağrılara miras kalmaz.
            env["KEMGU_TAM_TAKIM"] = "1"
            env["KEMGU_SURE_DIZINI"] = str(Path(td).resolve())
            from uzun_once import taramalari_bol
            komut = taramalari_bol(komut, is_sayisi, Path(td))
        profil_dizini = Path(td) / "profil"
        varsayilan = "1" if "test_tumu" in komut and sys.platform.startswith("linux") else "0"
        if env.get("KEMGU_PROFIL", varsayilan) == "1":
            import profil
            komut = profil.etkinlestir(komut, env, profil_dizini)
        # Alt make, üst make'in iş sunucusuna bağlanabilmeli.
        kod = subprocess.run(komut, env=env, close_fds=False, check=False).returncode
        # -k ile kırmızı takımda test_tumu tarifi çalışmaz.
        if "KEMGU_SURE_DIZINI" in env and "test_tumu" in a.komut:
            if not (Path(td) / "ozet.json").exists():
                rc = subprocess.run([sys.executable, "-B", "tests/qemu/sure_takimi.py"], env=env).returncode
                kod = kod or rc
            kayit = Path(td) / "olcum.tsv"
            (a.cikti / "olcum.tsv").write_bytes(kayit.read_bytes() if kayit.exists() else b"")
        ozet = profil.birlestir(profil_dizini) if profil_dizini.exists() else {}
        (a.cikti / "profil.json").write_text(json.dumps(ozet, sort_keys=True), encoding="utf-8")
        tekrarlar = {p.stem: int(p.read_text(encoding="ascii")) for p in acilis.glob("*.txt")}
    (a.cikti / "acilis.json").write_text(json.dumps(tekrarlar), encoding="utf-8")
    (a.cikti / "sonuc.json").write_text(
        json.dumps({"kod": kod, "sure": monotonic() - bas, "is": is_sayisi}) + "\n",
        encoding="utf-8")
    return kod


if __name__ == "__main__":
    sys.exit(main())
