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
from time import monotonic, sleep
from urllib.parse import urlsplit

from bellek import konak
from kabul import kapasite
from paket import sha, yap
from kaynak import sagligi_yaz
from takim import ARM_TCG_KOKLER, KOK, isci_ortam

PROTOKOL = Path(__file__).with_name("paket.py")
KAYNAK_OLCUMU = Path(__file__).with_name("kaynak.py")
KISA_SURE = 30
TAKIM_SURESI = 7200
KOPMA_SURESI = 60
SORGU_ARALIGI = 5


class BaglantiKoptu(RuntimeError):
    """Uzak kapıların doğrulanmış bir sonucu alınamadı."""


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


def uzak_is_siniri(ortam=os.environ):
    """KOSUCU_UZAK_IS: SSH koşucusundaki make işi sayısının üst sınırı (boş → koşucunun CPU sayısı).

    Her make işine IS_YEDEK bellek ayrılır; çok çekirdekli ama az bellekli koşucuda (ör. 12 iş, 15 GiB)
    konuk havuzu birkaç yüz MiB'e düşer ve yerleştirme hiçbir kapıyı koşucuya göndermez.
    """
    deger = ortam.get("KOSUCU_UZAK_IS", "").strip()
    if not deger:
        return None
    if not deger.isdigit() or int(deger) < 1:
        raise ValueError("KOSUCU_UZAK_IS pozitif bir tamsayı olmalı")
    return int(deger)


class SSH:
    def __init__(self, esleme):
        u = urlsplit(esleme)
        if (u.scheme != "ssh" or not u.hostname or not u.username or u.password
                or u.path or u.query or u.fragment
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", u.username)
                or not re.fullmatch(r"[A-Za-z0-9:_.-]+", u.hostname)
                or u.hostname.startswith("-")):
            raise ValueError("koşucu adresi ssh://kullanici@konak[:port] biçiminde olmalı")
        self.en_cok = uzak_is_siniri()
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
            raise BaglantiKoptu(f"koşucu bağlantısı koptu ({ad}): {hata}")
        if sonuc.returncode == 124:
            raise RuntimeError(f"koşucu zaman aşımı ({ad}): {hata}")
        if sonuc.returncode < 0 or sonuc.returncode in (137, 143):
            raise RuntimeError(f"koşucu süreci sonlandı ({ad}): rc={sonuc.returncode}: {hata}")
        raise RuntimeError(f"{ad}: rc={sonuc.returncode}: {hata}")


def yeniden_baglan(islem, olay):
    sinir = monotonic() + KOPMA_SURESI
    kopuk = False
    while True:
        try:
            sonuc = islem()
            if sonuc.returncode == 255:
                aktarim_kodu(sonuc, "SSH")
        except (BaglantiKoptu, subprocess.TimeoutExpired) as hata:
            if not kopuk:
                olay(f"Koşucu SSH bağlantısı kesildi: {hata}")
                kopuk = True
            if monotonic() >= sinir:
                raise BaglantiKoptu(f"SSH {KOPMA_SURESI:g} sn içinde dönmedi: {hata}") from hata
            sleep(SORGU_ARALIGI)
        else:
            if kopuk:
                olay("Koşucu SSH bağlantısı yeniden kuruldu.")
            return sonuc


def ayrik_komut(uzak, islem, *args):
    komut = ["python3", uzak / "depo/tools/kosucu/ayrik.py", islem, uzak, *args]
    if islem == "durum":
        return ["sh", "-c", 'if [ -f "$1/isci.lock" ]; then shift; exec "$@"; else echo kayıp; fi',
                "sh", uzak, *komut]
    return komut


def ayrik_kos(tasima, uzak, args, olay):
    def ssh(islem, *ek):
        return yeniden_baglan(
            lambda: tasima.kos(ayrik_komut(uzak, islem, *ek), capture_output=True, timeout=KISA_SURE),
            olay,
        )

    aktarim_kodu(ssh("baslat", *args), "uzak işçi başlatma")
    sinir = monotonic() + TAKIM_SURESI + KISA_SURE
    while True:
        r = ssh("durum")
        aktarim_kodu(r, "uzak işçi durumu")
        durum = r.stdout.decode("utf-8", errors="replace").strip()
        if durum == "kayıp":
            # WSL kapandıysa süreç kaybolabilir, sonuç diske hiç yazılmamış olabilir.
            raise BaglantiKoptu("uzak işçi sonlandı ve sonuç kaydı bulunamadı")
        if durum != "çalışıyor":
            kod = int(durum)
            if kod == 75:
                raise BaglantiKoptu("koşucuda başka bir uzak işçi çalışıyor")
            if not -64 <= kod < 256:
                raise ValueError(f"geçersiz uzak işçi çıkışı: {kod}")
            if kod:
                try:
                    log = tasima.kos(["cat", uzak / "isci.log"], capture_output=True, timeout=KISA_SURE)
                    return subprocess.CompletedProcess(args, kod, b"", log.stdout)
                except subprocess.TimeoutExpired:
                    pass
            return subprocess.CompletedProcess(args, kod, b"", b"")
        if monotonic() >= sinir:
            raise RuntimeError("uzak işçi zaman aşımı")
        sleep(SORGU_ARALIGI)


def aktar(tasima, uzak, cikti, kapilar, kaynak=None):
    if kaynak is None:
        paket = cikti.parent / f"{cikti.name}-kaynak.tar"
        bilgi = yap(KOK, paket)
    else:
        paket, bilgi = kaynak
    cikti.mkdir()
    (cikti / "kaynak.json").write_text(json.dumps(bilgi) + "\n", encoding="utf-8")
    def olay(mesaj):
        print(mesaj, flush=True)
        with (cikti / "baglanti.log").open("a", encoding="utf-8") as log:
            print(mesaj, file=log)

    def gonder():
        with paket.open("rb") as f:
            return tasima.kos(["sh", "-c", 'cat > "$1"', "sh", uzak / "kaynak.tar"],
                              stdin=f, stderr=subprocess.PIPE, timeout=KISA_SURE)

    def al():
        with sonuc_tar.open("wb") as f:
            return tasima.kos(["tar", "-C", uzak / "sonuc", "-cf", "-", "."],
                              stdout=f, stderr=subprocess.PIPE, timeout=KISA_SURE)

    print(f"Koşucu kaynak: {bilgi['commit']} · {'kirli fark dâhil' if bilgi['kirli'] else 'temiz'}", flush=True)
    ssh = isinstance(tasima, SSH)
    sonuc = yeniden_baglan(gonder, olay) if ssh else gonder()
    aktarim_kodu(sonuc, "kaynak gönderimi")
    kimlik = json.dumps(bilgi)
    kod = PROTOKOL.read_text(encoding="utf-8")
    try:
        r = tasima.kos(["python3", "-c", kod, uzak / "kaynak.tar", uzak / "depo", sha(paket), kimlik],
                       capture_output=True, timeout=KISA_SURE)
    except subprocess.TimeoutExpired as hata:
        if ssh:
            raise BaglantiKoptu("kaynak eşitlemesi zaman aşımına uğradı") from hata
        raise
    aktarim_kodu(r, "kaynak eşitleme")
    ust = (["--en-cok", str(tasima.en_cok), "--bellek-bolen", str(tasima.bolen)]
           if isinstance(tasima, Sahte) else
           ["--en-cok", str(tasima.en_cok)] if getattr(tasima, "en_cok", None) else [])
    hizlar = []
    if ARM_TCG_KOKLER.intersection(kapilar):
        hizlar.append("--arm-tcg")
    if os.environ.get("KOSUCU_X86_TCG") == "1" or os.environ.get("KEMGU_HIZLANDIRICI") == "tcg":
        hizlar.append("--tcg")
    args = ["timeout", "--kill-after=10s", str(TAKIM_SURESI), "python3",
            uzak / "depo/tools/kosucu/isci.py", *ust, *hizlar, uzak / "sonuc", kimlik, *kapilar]
    r = (ayrik_kos(tasima, uzak, args, olay) if ssh else
         tasima.kos(args, capture_output=True, timeout=TAKIM_SURESI + KISA_SURE))
    if r.returncode < 0 or r.returncode in (124, 137, 143) or (not ssh and r.returncode == 255):
        aktarim_kodu(r, "make")
    sonuc_tar = cikti.parent / f"{cikti.name}-sonuc.tar"
    try:
        veri = yeniden_baglan(al, olay) if ssh else al()
    except BaglantiKoptu:
        if r.returncode:
            raise RuntimeError(f"uzak işçi kırmızı (rc={r.returncode}), günlük alınamadı") from None
        raise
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
    adres: str
    def __call__(self, cikti, kapilar, kaynak=None):
        return aktar(self.tasima, self.yol, cikti, kapilar, kaynak)


def uzak_kaynaklari(tasima, *, arm_tcg=False):
    bilgi = {}
    if isinstance(tasima, Sahte):
        cpu, mib = konak()
        is_sayisi = min(cpu, tasima.en_cok)
        mib //= tasima.bolen
        wsl = False
    else:
        olcum = KAYNAK_OLCUMU.read_text(encoding="utf-8")
        komut = ["python3", "-c", olcum, "--uzak"]
        if arm_tcg:
            komut.append("--arm-tcg")
        if os.environ.get("KOSUCU_X86_TCG") == "1" or os.environ.get("KEMGU_HIZLANDIRICI") == "tcg":
            komut.append("--tcg")
        sonuc = tasima.kos(komut, capture_output=True, timeout=KISA_SURE)
        aktarim_kodu(sonuc, "koşucu sağlık ölçümü")
        bilgi = json.loads(sonuc.stdout)
        cpu, mib = bilgi.get("cpu"), bilgi.get("kullanilabilir_mib")
        if type(cpu) is not int or type(mib) is not int or cpu < 1 or mib < 0:
            raise ValueError("koşucu geçersiz kaynak ölçümü döndürdü")
        is_sayisi = min(cpu, tasima.en_cok) if getattr(tasima, "en_cok", None) else cpu
        wsl = bilgi["wsl"] is True
    tavan = kapasite(mib, is_sayisi)
    if not isinstance(tasima, Sahte) and tavan <= 0:
        raise ValueError(f"koşucuda {is_sayisi} make işinden sonra konuk belleği kalmıyor ({mib} MiB kullanılabilir)")
    return {**bilgi, "cpu": cpu, "kullanilabilir_mib": mib, "is": is_sayisi,
            "konuk_havuzu_mib": tavan, "wsl": wsl}


@contextmanager
def baglanti(esleme, cikti, yerel_is=None, *, sahte_sayisi=1, yedek_yerel=True,
             arm_tcg=False, yerel_llvm=None, saglik_adi="saglik-kosucu.json"):
    def olay(mesaj):
        print(mesaj, flush=True)
        with (cikti / "baglanti.log").open("a", encoding="utf-8") as log:
            print(mesaj, file=log)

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
        olay(f"KOSUCU ulaşılamadı ({esleme}): {hata}.{yedek}")
        yield None
        return
    try:
        kaynaklar = uzak_kaynaklari(tasima, arm_tcg=arm_tcg)
        if isinstance(tasima, SSH):
            sagligi_yaz(cikti / saglik_adi, esleme, kaynaklar)
            if yerel_llvm is not None and kaynaklar["llvm_ana"] != yerel_llvm:
                raise ValueError(f"{esleme}: LLVM ana sürümü uyuşmuyor "
                                 f"(yerel {yerel_llvm}, koşucu {kaynaklar['llvm_ana']})")
        uzak = bos_yuva(tasima, kok)
    except (BaglantiKoptu, subprocess.TimeoutExpired) as hata:
        olay(f"Koşucu hazırlanırken erişim kesildi ({esleme}): {hata}")
        yield None
        return
    if isinstance(tasima, Sahte):
        print(f"KOSUCU=sahte: çalışma ağacı {uzak}", flush=True)
    bag = Uzak(tasima, uzak, kaynaklar, esleme)
    try:
        yield bag
    finally:
        temizle(tasima, uzak)


def temizle(tasima, uzak):
    try:
        if isinstance(tasima, SSH):
            r = tasima.kos(ayrik_komut(uzak, "durum"), capture_output=True, timeout=8)
            if r.returncode or r.stdout.strip() == "çalışıyor".encode():
                print(f"Koşucu çalışma dizini sonuç incelemesi için kaldı: {uzak}", flush=True)
                return
        r = tasima.kos(["rm", "-rf", "--", uzak], stderr=subprocess.PIPE, timeout=KISA_SURE)
        if r.returncode:
            print(f"Koşucu geçici dizini temizlenemedi: {uzak} (rc={r.returncode})", flush=True)
    except (OSError, subprocess.TimeoutExpired) as hata:
        print(f"Koşucu geçici dizini temizlenemedi: {uzak}: {hata}", flush=True)
