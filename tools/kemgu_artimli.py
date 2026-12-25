#!/usr/bin/env python3
"""[D-825] D7e3 — KEMGU artımlı (incremental) derleme sürücüsü.

belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §3.2 D7e3. Bir programı birim başına derler ve
yalnız GİRDİSİ değişen birimleri yeniden derler:

  * Birimler: giriş dosyası (`--birim`) + `--bagimliliklar` listesindeki her modül
    (`--birim-modul <yol>`). Her birim `--arayuz-dizini` ile derlenir: içe aktardığı
    modüllerin KAYNAĞI yerine arayüzünü okur (D7e2); çevrilemeyen arayüz (JENERIK, A2)
    kaynağa düşer.
  * Birimin GİRDİ KARMASI = kendi kaynağı + okuduğu her modülün girdisi: arayüzden okunduysa
    ARAYÜZ karması, kaynaktan okunduysa KAYNAK karması (+ derleyici ikilisinin karması).
    Gövdesi değişen modülün arayüzü değişmez (K3) → onu içe aktaranlar yeniden DERLENMEZ.
  * Önbellek dizini: `<yol>.kemi` (arayüz), `<birim>.ll/.o`, `<birim>.karma` (girdi karması + nesnenin
    kendi karması). Her dosya geçici adla yazılıp tek adımda yerine geçer. Araç nerede kesilirse kesilsin ya da
    iki araç aynı önbellekte koşsun, kaydıyla uyuşmayan nesne kullanılmaz ([D-1049], C96-002).

Çıktı (stdout, kapı okur): her birim için `DERLENDI <birim>` ya da `ATLANDI <birim>`,
sonda `BAGLANDI <ikili>`. Hata → çıkış 1.
"""
import argparse
import hashlib
import os
import subprocess
import sys


def karma(veri):
    return hashlib.sha256(veri).hexdigest()


def dosya_karmasi(yol):
    with open(yol, "rb") as f:
        return karma(f.read())


def kos(komut, cwd=None):
    r = subprocess.run(komut, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return r.returncode, r.stdout, r.stderr


def bagimliliklar(kemgu, dosya, arayuz_dizini=None, modul=None):
    """`--bagimliliklar` → [(yol, dosya, kip)]; kip `kaynak` | `arayuz`. `modul`: `dosya`nın kendi modül yolu
    (komşularını ana programdaki adlarıyla listeler, [D-1069])."""
    komut = [kemgu, "--bagimliliklar"]
    if arayuz_dizini:
        komut += ["--arayuz-dizini", arayuz_dizini]
    if modul:
        komut += ["--birim-modul", modul]
    komut.append(dosya)
    rc, out, err = kos(komut)
    if rc != 0:
        raise SystemExit(f"--bagimliliklar başarısız ({dosya}): {err.decode('utf-8', 'replace')[:300]}")
    sonuc = []
    for satir in out.decode("utf-8").splitlines():
        satir = satir.rstrip("\r")
        if not satir:
            continue
        alan = satir.split("\t")
        if len(alan) != 3:
            raise SystemExit(f"--bagimliliklar beklenmeyen satır: {satir!r}")
        sonuc.append(tuple(alan))
    return sonuc


def yaz_degisirse(yol, veri):
    """Yalnız içerik değişince yaz (karma karşılaştırması içerikten, mtime'dan değil)."""
    if os.path.exists(yol):
        with open(yol, "rb") as f:
            if f.read() == veri:
                return
    yaz(yol, veri)


def yaz(yol, veri):
    """Okuyan ya eski ya yeni içeriği görür; yarım dosya görünmez."""
    os.makedirs(os.path.dirname(yol) or ".", exist_ok=True)
    gecici = f"{yol}.{os.getpid()}"
    with open(gecici, "wb") as f:
        f.write(veri)
    os.replace(gecici, yol)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--derleyici", required=True, help="birim derleyicisi (C kemgu ya da self codegen)")
    ap.add_argument("--kemgu", required=True, help="--bagimliliklar ve --arayuz için C derleyicisi")
    ap.add_argument("--runtime", required=True, help="kdl_runtime.o")
    ap.add_argument("--onbellek", required=True, help="önbellek dizini")
    ap.add_argument("--cikti", required=True, help="bağlanan ikili")
    ap.add_argument("--clang", default="clang")
    ap.add_argument("--tahliye-yok", action="store_true", help="birimleri bellek tahliyesi olmadan derle")
    ap.add_argument("giris", help="giriş .kem dosyası")
    a = ap.parse_args()

    ob = a.onbellek
    ay = os.path.join(ob, "arayuz")
    os.makedirs(ay, exist_ok=True)
    derleyici_karmasi = dosya_karmasi(a.derleyici)

    # 1) Modüller ve arayüzleri. Arayüz yalnız modülün kendi kaynağına bağlıdır (--arayuz modül
    #    yüklemez) → önce hepsi üretilir; içerik değişmediyse dosyaya dokunulmaz.
    moduller = bagimliliklar(a.kemgu, a.giris)
    kaynak_k, arayuz_k = {}, {}
    for yol, dosya, _ in moduller:
        kaynak_k[yol] = dosya_karmasi(dosya)
        rc, out, err = kos([a.kemgu, "--arayuz", dosya])
        if rc != 0:
            raise SystemExit(f"--arayuz başarısız ({dosya}): {err.decode('utf-8', 'replace')[:300]}")
        yaz_degisirse(os.path.join(ay, yol.replace("::", "/") + ".kemi"), out)
        arayuz_k[yol] = karma(out)

    # 2) Birimler: her modül + giriş. Girdi karması = derleyici + kendi kaynağı + okuduğu her
    #    modülün (arayüzden okunduysa) arayüz / (kaynaktan okunduysa) kaynak karması.
    birimler = [(yol, dosya) for yol, dosya, _ in moduller] + [(None, a.giris)]
    nesneler = []
    for yol, dosya in birimler:
        ad = yol if yol else "__giris__"
        temel = os.path.join(ob, "birim", ad.replace("::", "/"))
        okunan = bagimliliklar(a.kemgu, dosya, ay, yol)
        parcalar = [derleyici_karmasi, dosya_karmasi(dosya), yol or "-"]
        if a.tahliye_yok:
            parcalar.append("--tahliye-yok")
        for dy, _, kip in sorted(okunan):
            if dy not in kaynak_k:
                raise SystemExit(f"{ad}: bağımlılık '{dy}' giriş listesinde yok")
            parcalar.append(f"{dy}={kip}:{arayuz_k[dy] if kip == 'arayuz' else kaynak_k[dy]}")
        girdi = karma("\n".join(parcalar).encode("utf-8"))
        karma_yol, ll, o = temel + ".karma", temel + ".ll", temel + ".o"
        guncel = False
        if os.path.exists(karma_yol) and os.path.exists(o):
            with open(karma_yol, "r", encoding="utf-8") as f:
                guncel = f.read().split() == [girdi, dosya_karmasi(o)]
        if guncel:
            print(f"ATLANDI {ad}")
        else:
            komut = [a.derleyici, "--llvm"] + (["--tahliye-yok"] if a.tahliye_yok else [])
            komut += (["--birim-modul", yol] if yol else ["--birim"])
            komut += ["--arayuz-dizini", ay, dosya]
            rc, out, err = kos(komut)
            if rc != 0:
                raise SystemExit(f"{ad}: derlenemedi: {(err or out).decode('utf-8', 'replace')[:400]}")
            # Uzantı `.ll` kalmalı: clang girdinin türünü ondan anlar.
            g_ll, g_o = f"{temel}.{os.getpid()}.ll", f"{temel}.{os.getpid()}.o"
            yaz(g_ll, out)
            rc, _, err = kos([a.clang, "-O0", "-w", "-c", g_ll, "-o", g_o])
            if rc != 0:
                raise SystemExit(f"{ad}: clang -c başarısız: {err.decode('utf-8', 'replace')[:400]}")
            nesne = dosya_karmasi(g_o)
            os.replace(g_ll, ll)
            os.replace(g_o, o)
            yaz(karma_yol, f"{girdi} {nesne}\n".encode("ascii"))
            print(f"DERLENDI {ad}")
        nesneler.append(o)

    rc, _, err = kos([a.clang, "-w"] + nesneler + [a.runtime, "-o", a.cikti])
    if rc != 0:
        raise SystemExit(f"bağlama başarısız: {err.decode('utf-8', 'replace')[:400]}")
    print(f"BAGLANDI {a.cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
