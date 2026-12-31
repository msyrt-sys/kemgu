"""Geçici kâhin çıktılarını build altında tutar ve hata günlüğünü korur."""
import os
import shutil
import stat
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path


BUILD = Path(__file__).resolve().parents[2] / 'build'

# [D-888] G30: kâhinler QMP / `-netdev stream` UNIX soketlerini bu dizinin İÇİNE açar. `sun_path` 108 bayttır
# (NUL dahil). 97 karakterlik bir worktree yolunda ~90 QEMU kapısı 1 sn'de rc=1 ile düştü ve kapılar bunu
# `bekle` zaman aşımı olarak gösterdi — soket yolu hatası olarak DEĞİL (teşhis edilemez). Dizin açılırken
# en uzun soket adı payıyla ölçülür; sığmıyorsa açık tanıyla durulur.
# [D-901] Denetim SOKET AÇAN çağıranlar içindir (`soket=True`, varsayılan). Soket açmayan çağıranlar
# (`surec_elf.py` ELF derlemesi, `uefi_imaj.py` imaj kurulumu) iç içe bir `dir=` verir ve CI'da yol daha
# uzundur (`/home/runner/work/kemgu/kemgu/build/surec.XXXXXX/kullanici/...` 112 bayt) → D-888 bu
# çağıranları SAHTE kırmızıya çeviriyordu (#366 Linux CI, `kem_os_usb_tani.img` Error 1); yerelde
# kısa worktree yolu yüzünden görünmezdi. Bunlar `soket=False` geçer.
SUN_PATH = 108
SOKET_PAYI = 32   # '/' + en uzun soket adı ("dalga12.sock" 12) + alt dizin payı


def kusur_kaydet(ad, yaz):
    """Başka bir koşumun hata görüntüsünü ezmeden tanı yolunu bildir."""
    with tempfile.NamedTemporaryFile(dir=BUILD, prefix=ad+'-', suffix='.ppm', delete=False) as f:
        yaz(f)
    print(f'Tanı görüntüsü: {f.name}', file=sys.stderr)
    return Path(f.name)


def soket_yolu_denetle(yol):
    uz = len(os.fsencode(str(yol))) + SOKET_PAYI
    if uz > SUN_PATH - 1:
        raise RuntimeError(f'UNIX soket yolu sun_path sınırını aşar: {yol} ({uz} > {SUN_PATH - 1} bayt) — '
                           'QEMU QMP/stream soketleri açılamaz; worktree yolunu kısalt')


@contextmanager
def calisma_dizini(prefix='qemu-', dir=None, soket=True):
    kok = Path(dir).resolve() if dir is not None else BUILD
    if kok != BUILD and BUILD not in kok.parents:
        kok = BUILD
    kok.mkdir(parents=True, exist_ok=True)
    yol = tempfile.mkdtemp(prefix='kemgu-py.' + prefix, dir=kok)
    if soket:
        try:
            soket_yolu_denetle(yol)
        except RuntimeError:
            guvenli_sil(yol)
            raise
    try:
        yield yol
    except BaseException:
        print(f'Tanı dizini: {yol}', file=sys.stderr)
        raise
    else:
        guvenli_sil(yol)


def _salt_okunuru_ac(islev, yol, _hata):
    # [D-784] Windows'ta git nesne dosyaları salt okunurdur; rmtree izin değiştirmeden silemez
    # (WinError 5, Windows CI'da calistir_kapi_secici'nin git örneğinde ölçüldü). Yazma iznini
    # aç ve aynı işlemi bir kez daha dene; yine olmazsa hata yükselir (sessiz atlama yok).
    # POSIX'te silme üst dizinin yazma iznine bağlıdır; ikisini de aç.
    os.chmod(os.path.dirname(yol) or '.', stat.S_IRWXU)
    os.chmod(yol, stat.S_IWRITE | stat.S_IREAD)
    islev(yol)


def guvenli_sil(yol):
    if sys.version_info >= (3, 12):
        shutil.rmtree(yol, onexc=_salt_okunuru_ac)
    else:
        shutil.rmtree(yol, onerror=_salt_okunuru_ac)
