#!/bin/sh
set -eu
exec python3 -I -S -B -X utf8 - "$0" "$@" <<'PY'
"""Doğrulanmış bir ağacı tek bağ değişimiyle etkinleştir."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys


class Secenekler(argparse.ArgumentParser):
    def error(self, message):
        sys.exit("Hedef belirtin: kur.sh --hedef DİZİN [--kaldir] (başında - kullanmayın).")


p = Secenekler(prog="kur.sh", allow_abbrev=False)
p.add_argument("--hedef", required=True)
p.add_argument("--kaldir", action="store_true")
a = p.parse_args(sys.argv[2:])


def dosyalar(kok, eksilebilir=False):
    liste = kok / "SHA256SUMS"
    if liste.is_symlink():
        sys.exit("Özet listesi bağ olamaz.")
    veri = liste.read_bytes()
    sonuc = {"SHA256SUMS": hashlib.sha256(veri).hexdigest()}
    try:
        satirlar = veri.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        sys.exit("Özet listesi UTF-8 olmalı.")
    for satir in satirlar:
        m = re.fullmatch(r"([0-9a-f]{64})  ([^\\]+)", satir)
        if not m or m[2] in sonuc or {"", ".", ".."} & set(m[2].split("/")):
            sys.exit("Geçersiz özet listesi.")
        sonuc[m[2]] = m[1]
    if not {"kemgu", "bin/kemgu", "SURUM", "runtime/kdl_runtime.o", "kur.sh"} <= sonuc.keys():
        sys.exit("Eksik paket.")
    for ad, ozet in sonuc.items():
        yol = kok / ad
        if eksilebilir and not os.path.lexists(yol) and yol.resolve() == kok / ad:
            continue
        if (not yol.is_file() or yol.resolve() != kok.resolve() / ad
                or hashlib.sha256(yol.read_bytes()).hexdigest() != ozet):
            sys.exit(f"Sağlama hatası: {ad}")
    return sonuc


# "-y" önceki paketlerde de hedefi kurucunun açtığını gösterir.
KIMLIK = r"[0-9a-f]{64}(?:-y)?"
ISLEM = re.compile(rf"\.kemgu-islem-({KIMLIK}|x)\.({KIMLIK}|x)")
SAHIP = "user.kemgu.hedef"


def surum(kimlik):
    return hedef / (".kemgu-" + kimlik)


def etkin():
    if not giris.is_symlink():
        if giris.exists():
            sys.exit("Hedefte kullanıcı dosyası var.")
        return "x"
    m = re.fullmatch(rf"\.kemgu-({KIMLIK})/kemgu", os.readlink(giris))
    if not m or surum(m[1]).is_symlink():
        sys.exit("Yabancı kurulum bağı.")
    return m[1]


def dogrula(dizin, kimlik, eksilebilir=False):
    if dizin.is_symlink():
        sys.exit("Sürüm dizini bağ olamaz.")
    if not (dizin / "SHA256SUMS").is_file():
        sys.exit(f"Sürüm dizinini başka bir yere taşıyın ve yeniden deneyin: {dizin}")
    kayit = dosyalar(dizin, eksilebilir)
    if kayit["SHA256SUMS"] != kimlik[:64]:
        sys.exit("Kurulu özet listesi değişmiş.")
    return kayit


def temizle(sil, eski):
    # Liste en son silinir. Kesinti sonrasında yalnız hâlâ özeti tutan
    # üyeleri sil, eksilmiş olanları ve kullanıcı eklerini ayırt et.
    liste = sil / "SHA256SUMS"
    if os.path.lexists(liste):
        kayit = dogrula(sil, eski, eksilebilir=True)
        del kayit["SHA256SUMS"]
        for ad in kayit:
            (sil / ad).unlink(missing_ok=True)
        ustler = {d for ad in kayit for d in Path(ad).parents if d.parts}
        for d in sorted(ustler, key=lambda d: (len(d.parts), d), reverse=True):
            yol = sil / d
            if yol.is_dir() and not any(yol.iterdir()):
                yol.rmdir()
        liste.unlink()
    if any(sil.iterdir()):
        # Kullanıcının notları aynı yolda kalsın.
        sil.rename(surum(eski))
    else:
        sil.rmdir()


def surum_no(dizin):
    metin = (dizin / "SURUM").read_text(encoding="utf-8").strip()
    m = re.fullmatch(r"([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([a-zA-Z0-9]+))?", metin)
    if not m:
        sys.exit("Geçersiz sürüm numarası.")
    # Son sürüm adaylardan sonra gelir. aday10, aday2'den yenidir.
    ek = tuple((1, int(s)) if s.isdigit() else (0, s)
               for s in re.findall(r"[0-9]+|[a-zA-Z]+", m[4] or ""))
    return (int(m[1]), int(m[2]), int(m[3]), not ek, ek), metin


def tamamla(islem, eski, yeni):
    """Dizin adı işlem kaydıdır. Bağın gösterdiği sürüm geçiş noktasını belirler."""
    ara, bag, sil = (islem / ad for ad in ("paket", "kemgu", "sil"))
    simdi = etkin()
    if (islem.is_symlink() or sil.is_symlink() or eski == yeni
            or simdi not in (eski, yeni)):
        sys.exit("Kurulum işlem dizini tutarsız.")
    # Yeniden çalıştırmalar arasında iki ağaçtan biri düzenlenmiş olabilir.
    if simdi != "x" and not (yeni == "x" and sil.exists()):
        dogrula(surum(simdi), simdi)
    if yeni != "x" and simdi == eski:
        if not os.path.lexists(surum(yeni)):
            # Yalnız özel çalışma dizinindeki yayımlanmamış kopya yarım.
            if ara.exists():
                shutil.rmtree(ara)
            islem.rmdir()
            return
        dogrula(surum(yeni), yeni)
        if not bag.is_symlink():
            bag.symlink_to(surum(yeni).name + "/kemgu")
        if os.readlink(bag) != surum(yeni).name + "/kemgu":
            sys.exit("Geçici kurulum bağı değişmiş.")
        if eski != "x":
            once, once_ad = surum_no(surum(eski))
            sonra, sonra_ad = surum_no(surum(yeni))
            if sonra < once:
                print(f"Uyarı: {once_ad} yerine eski sürüm {sonra_ad} kuruluyor.", file=sys.stderr)
        bag.replace(giris)
    if eski != "x":
        once = surum(eski)
        if not sil.exists() and (simdi == eski or (once / "SHA256SUMS").exists()):
            if simdi != eski:
                dogrula(once, eski)
            once.rename(sil)
        if yeni == "x" and simdi == eski:
            giris.unlink()
        if sil.exists():
            temizle(sil, eski)
    islem.rmdir()


def kur(olusturdu, liste):
    yarim = [(d, m[1], m[2]) for d in hedef.iterdir() if (m := ISLEM.fullmatch(d.name))]
    if len(yarim) > 1:
        sys.exit("Birden çok yarım kurulum var.")
    if yarim:
        dizin, once, sonra = yarim[0]
        tamamla(dizin, once, sonra)
        olusturdu = once.endswith("-y") or sonra.endswith("-y")

    eski = etkin()
    if eski != "x":
        dogrula(surum(eski), eski)
    sahip = olusturdu or eski.endswith("-y")
    if a.kaldir:
        if eski == "x" and not (yarim or sahip):
            sys.exit("Kurulum bulunamadı.")
        yeni = "x"
    else:
        ozet = liste["SHA256SUMS"]
        # Eski kurucu ilk taşımanın ardından işlem kaydı bırakmıyordu.
        if eski == "x" and surum(ozet + "-y").is_dir():
            sahip = True
        yeni = ozet + ("-y" if sahip else "")
        if eski != yeni and os.path.lexists(surum(yeni)):
            dogrula(surum(yeni), yeni)

    if eski != yeni:
        islem = hedef / f".kemgu-islem-{eski}.{yeni}"
        islem.mkdir(mode=0o700)
        if yeni != "x" and not surum(yeni).exists():
            ara = islem / "paket"
            for yol in liste:
                cikti = ara / yol
                cikti.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(kaynak / yol, cikti)
                cikti.chmod(0o755 if yol in ("kemgu", "bin/kemgu", "kur.sh") else 0o644)
            if dosyalar(ara) != liste:
                sys.exit("Kopyalama sırasında paket değişti.")
            ara.rename(surum(yeni))
        tamamla(islem, eski, yeni)
    if a.kaldir and sahip and not any(hedef.iterdir()):
        hedef.rmdir()


def kilitli_kur(liste):
    while True:
        olusturdu = False
        if not a.kaldir:
            try:
                hedef.mkdir(parents=True)
                olusturdu = True
            except FileExistsError:
                pass
        try:
            fd = os.open(hedef, os.O_DIRECTORY | os.O_NOFOLLOW)
        except FileNotFoundError:
            if a.kaldir:
                sys.exit("Kurulum bulunamadı.")
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            # Beklerken hedef silinmiş ya da aynı adla yeniden açılmış olabilir.
            try:
                simdi = hedef.lstat()
            except FileNotFoundError:
                continue
            if not os.path.samestat(os.fstat(fd), simdi):
                continue
            # İşlem dizini ile boş hedefin rmdir çağrıları arasındaki kesinti.
            # Öznitelik yoksa bu dar aralıkta boş hedefi kullanıcıya bırak.
            try:
                if olusturdu:
                    os.setxattr(fd, SAHIP, b"1")
                elif not any(hedef.iterdir()):
                    olusturdu = os.getxattr(fd, SAHIP) == b"1"
            except OSError:
                pass
            kur(olusturdu, liste)
            return
        finally:
            os.close(fd)


try:
    kaynak = Path(sys.argv[1]).resolve().parent
    if not a.hedef or a.hedef.startswith("-") or ".." in Path(a.hedef).parts:
        sys.exit("Hedef boş olamaz, - ile başlayamaz ve .. içeremez.")
    yol = Path(a.hedef).expanduser().absolute()
    hedef = yol.parent.resolve() / yol.name
    giris = hedef / "kemgu"
    if hedef != yol:
        print(f"Gerçek hedef: {hedef}")
    if hedef.is_symlink():
        sys.exit("Hedef simgesel bağ olamaz.")
    liste = None if a.kaldir else dosyalar(kaynak)
    if liste:
        surum_no(kaynak)
    kilitli_kur(liste)
except PermissionError as hata:
    sys.exit(f"Erişim iznini düzeltip yeniden deneyin: {hata.filename}")
except OSError as hata:
    sys.exit(f"Dosya işlemi tamamlanamadı: {hata.strerror or hata}")
except (ValueError, RuntimeError):
    sys.exit("Geçersiz paket verisi veya dosya yolu.")
PY
