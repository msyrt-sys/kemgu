"""Kaynak ve sonuçlar için yerel veya OpenSSH taşıma bağlamı."""
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import tarfile
from urllib.parse import urlsplit

from bellek import konak
from kabul import kapasite
from paket import sha, yap
from takim import ARM_TCG_KOKLER, KOK, isci_ortam

PROTOKOL = Path(__file__).with_name("paket.py")
KAYNAK_OLCUMU = Path(__file__).with_name("kaynak.py")
KISA_SURE = 30
TAKIM_SURESI = 7200


def sureli(komut, *, timeout, capture_output=False, **ayar):
    if capture_output:
        ayar.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with subprocess.Popen(komut, env=isci_ortam(), start_new_session=True, **ayar) as surec:
        try:
            cikti, hata = surec.communicate(timeout=timeout)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            try:
                os.killpg(surec.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            surec.communicate()
            raise
    return subprocess.CompletedProcess(komut, surec.returncode, cikti, hata)


class SSH:
    def __init__(self, esleme):
        u = urlsplit(esleme)
        if (u.scheme != "ssh" or not u.hostname or not u.username or u.password
                or u.path or u.query or u.fragment
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", u.username)
                or not re.fullmatch(r"[A-Za-z0-9:_.-]+", u.hostname)
                or u.hostname.startswith("-")):
            raise ValueError("koşucu adresi ssh://kullanici@konak[:port] biçiminde olmalı")
        self.komut = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
                      "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
                      "-o", "ControlMaster=no", "-o", "ServerAliveInterval=5",
                      "-o", "ServerAliveCountMax=3", "-p", str(u.port or 22), "-l", u.username,
                      "--", u.hostname]

    def kos(self, args, **ayar):
        return sureli([*self.komut, shlex.join(map(str, args))], **ayar)


class Sahte:
    def __init__(self, kok, yerel_is=None, sahte_sayisi=1):
        self.bolen = max(1, sahte_sayisi)
        self.kok = Path(kok).resolve()
        self.kok.mkdir(parents=True, exist_ok=True)
        if yerel_is is None:
            self.en_cok = 4
        else:
            cpu, _ = konak()
            self.en_cok = max(1, min(cpu // 2, (cpu - yerel_is) // self.bolen))

    def kos(self, args, **ayar):
        return sureli(list(map(str, args)), cwd=self.kok, **ayar)


def aktarim_kodu(sonuc, ad):
    if sonuc.returncode:
        hata = (sonuc.stderr or b"").decode("utf-8", errors="replace").strip()
        if sonuc.returncode == 255:
            raise RuntimeError(f"koşucu bağlantısı koptu ({ad}): {hata}")
        if sonuc.returncode == 124:
            raise RuntimeError(f"koşucu zaman aşımı ({ad}): {hata}")
        if sonuc.returncode < 0 or sonuc.returncode in (137, 143):
            raise RuntimeError(f"koşucu süreci sonlandı ({ad}): rc={sonuc.returncode}: {hata}")
        raise RuntimeError(f"{ad}: rc={sonuc.returncode}: {hata}")


def aktar(tasima, uzak, cikti, kapilar, kaynak=None):
    if kaynak is None:
        paket = cikti.parent / f"{cikti.name}-kaynak.tar"
        bilgi = yap(KOK, paket)
    else:
        paket, bilgi = kaynak
    cikti.mkdir()
    (cikti / "kaynak.json").write_text(json.dumps(bilgi) + "\n", encoding="utf-8")
    print(f"Koşucu kaynak: {bilgi['commit']} · {'kirli fark dâhil' if bilgi['kirli'] else 'temiz'}", flush=True)
    with paket.open("rb") as f:
        sonuc = tasima.kos(["sh", "-c", 'cat > "$1"', "sh", uzak / "kaynak.tar"],
                           stdin=f, stderr=subprocess.PIPE, timeout=KISA_SURE)
    aktarim_kodu(sonuc, "kaynak gönderimi")
    kimlik = json.dumps(bilgi)
    kod = PROTOKOL.read_text(encoding="utf-8")
    r = tasima.kos(["python3", "-c", kod, uzak / "kaynak.tar", uzak / "depo", sha(paket), kimlik],
                   capture_output=True, timeout=KISA_SURE)
    aktarim_kodu(r, "kaynak eşitleme")
    ust = (["--en-cok", str(tasima.en_cok), "--bellek-bolen", str(tasima.bolen)]
           if isinstance(tasima, Sahte) else [])
    hizlar = []
    if ARM_TCG_KOKLER.intersection(kapilar):
        hizlar.append("--arm-tcg")
    if os.environ.get("KOSUCU_X86_TCG") == "1" or os.environ.get("KEMGU_HIZLANDIRICI") == "tcg":
        hizlar.append("--tcg")
    args = ["timeout", "--kill-after=10s", str(TAKIM_SURESI), "python3",
            uzak / "depo/tools/kosucu/isci.py", *ust, *hizlar, uzak / "sonuc", kimlik, *kapilar]
    r = tasima.kos(args, capture_output=True, timeout=TAKIM_SURESI + KISA_SURE)
    if r.returncode < 0 or r.returncode in (124, 137, 143, 255):
        aktarim_kodu(r, "make")
    sonuc_tar = cikti.parent / f"{cikti.name}-sonuc.tar"
    with sonuc_tar.open("wb") as f:
        veri = tasima.kos(["tar", "-C", uzak / "sonuc", "-cf", "-", "."],
                          stdout=f, stderr=subprocess.PIPE, timeout=KISA_SURE)
    aktarim_kodu(veri, "sonuç geri alma")
    try:
        with tarfile.open(sonuc_tar) as tar:
            tar.extractall(cikti, filter="data")
    except tarfile.TarError as hata:
        raise RuntimeError(f"sonuç geri alma arşivi bozuk: {hata}") from hata
    if not (cikti / "sonuc.json").is_file():
        aktarim_kodu(r, "make")
        raise RuntimeError("koşucu sonuç kaydı eksik")
    if r.returncode != json.loads((cikti / "sonuc.json").read_text(encoding="utf-8"))["kod"]:
        raise RuntimeError("koşucu make çıkışı ile sonuç kaydı uyuşmuyor")
    if r.returncode:
        print(f"Koşucu make kırmızı: rc={r.returncode}", flush=True)
    kaynaklar = cikti / "kaynaklar.json"
    if kaynaklar.is_file():
        secim = json.loads(kaynaklar.read_text(encoding="utf-8"))
        print(f"Koşucu kaynak sınırı: {secim['cpu']} CPU · "
              f"{secim['kullanilabilir_mib']} MiB · -j{secim['is']}", flush=True)
    return r.returncode


def bos_yuva(tasima, kok):
    r = tasima.kos(["mktemp", "-d", kok / "k38.XXXXXXXX"], capture_output=True, timeout=KISA_SURE)
    aktarim_kodu(r, "koşucu çalışma dizini")
    yanit = r.stdout.decode("utf-8").strip()
    yol = Path(yanit)
    if yol.parent != kok or not re.fullmatch(r"k38\.[A-Za-z0-9]{8}", yol.name):
        raise ValueError("koşucunun çalışma dizini yanıtı geçersiz")
    return yol


@dataclass
class Uzak:
    tasima: SSH | Sahte
    yol: Path
    kaynaklar: dict

    def __call__(self, cikti, kapilar, kaynak=None):
        return aktar(self.tasima, self.yol, cikti, kapilar, kaynak)


def uzak_kaynaklari(tasima):
    if isinstance(tasima, Sahte):
        cpu, mib = konak()
        is_sayisi = min(cpu, tasima.en_cok)
        mib //= tasima.bolen
        wsl = False
    else:
        olcum = KAYNAK_OLCUMU.read_text(encoding="utf-8")
        sonuc = tasima.kos(["python3", "-c", olcum], capture_output=True, timeout=KISA_SURE)
        aktarim_kodu(sonuc, "koşucu kaynak ölçümü")
        bilgi = json.loads(sonuc.stdout)
        cpu, mib = bilgi.get("cpu"), bilgi.get("kullanilabilir_mib")
        if type(cpu) is not int or type(mib) is not int or cpu < 1 or mib < 0:
            raise ValueError("koşucu geçersiz kaynak ölçümü döndürdü")
        is_sayisi = cpu
        wsl = bilgi["wsl"] is True
    return {"cpu": cpu, "kullanilabilir_mib": mib, "is": is_sayisi,
            "konuk_havuzu_mib": kapasite(mib, is_sayisi), "wsl": wsl}


@contextmanager
def baglanti(esleme, _cikti, yerel_is=None, *, sahte_sayisi=1, yedek_yerel=True):
    if esleme == "yerel":
        print("KOSUCU=yerel: tüm kapılar yerelde", flush=True)
        yield None
        return
    sahte_yol = esleme.removeprefix("sahte:") if esleme.startswith("sahte:") else None
    if sahte_yol == "":
        raise ValueError("sahte koşucu için dizin gerekli")
    tasima = Sahte(sahte_yol, yerel_is, sahte_sayisi) if sahte_yol is not None else SSH(esleme)
    kok = tasima.kok if isinstance(tasima, Sahte) else Path("/tmp")
    try:
        r = tasima.kos(["true"], capture_output=True, timeout=8)
        if r.returncode:
            hata = r.stderr.decode("utf-8", errors="replace").strip() or f"rc={r.returncode}"
            raise RuntimeError(hata)
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as hata:
        yedek = " Tüm kapılar yerelde." if yedek_yerel else ""
        print(f"KOSUCU ulaşılamadı ({esleme}): {hata}.{yedek}", flush=True)
        yield None
        return
    kaynaklar = uzak_kaynaklari(tasima)
    uzak = bos_yuva(tasima, kok)
    if isinstance(tasima, Sahte):
        print(f"KOSUCU=sahte: çalışma ağacı {uzak}", flush=True)
    try:
        yield Uzak(tasima, uzak, kaynaklar)
    finally:
        try:
            r = tasima.kos(["rm", "-rf", "--", uzak], stderr=subprocess.PIPE, timeout=KISA_SURE)
            if r.returncode:
                print(f"Koşucu geçici dizini temizlenemedi: {uzak} (rc={r.returncode})", flush=True)
        except (OSError, subprocess.TimeoutExpired) as hata:
            print(f"Koşucu geçici dizini temizlenemedi: {uzak}: {hata}", flush=True)
