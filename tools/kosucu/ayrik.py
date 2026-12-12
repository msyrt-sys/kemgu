"""SSH oturumundan bağımsız tek bir make işçisini başlatır ve izler."""
import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys


def kilitle(fd):
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def baslat(yuva, komut):
    with (yuva / "isci.lock").open("ab") as tutamac:
        if (yuva / "cikis").exists() or not kilitle(tutamac):
            return
        # Denetleyici kilidi devralır. İkinci bir SSH çağrısı aynı işi başlatamaz.
        fd = tutamac.fileno()
        with (yuva / "isci.log").open("ab") as log:
            subprocess.Popen([sys.executable, __file__, "kos", str(yuva), str(fd), *komut],
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                             start_new_session=True, pass_fds=(fd,))


def kos(yuva, fd, komut):
    # Ağ kesintisinden sonra eski iş hâlâ koşabilir. Aynı kullanıcı için
    # ikinci uzak takım, ilk iş ve alt süreçleri bitene kadar başlamaz.
    yol = Path(f"/tmp/k40-kosucu-{os.getuid()}.lock")
    try:
        konak_fd = os.open(yol, os.O_CREAT | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
        with os.fdopen(konak_fd, "wb"):
            if kilitle(konak_fd):
                kod = subprocess.run(komut, pass_fds=(konak_fd, fd), check=False).returncode
            else:
                kod = 75
                print("Koşucuda başka bir uzak işçi çalışıyor", flush=True)
    except OSError as hata:
        kod = 1
        print(hata, file=sys.stderr, flush=True)
    gecici = yuva / "cikis.yeni"
    gecici.write_text(f"{kod}\n", encoding="ascii")
    gecici.replace(yuva / "cikis")


def durum(yuva):
    with (yuva / "isci.lock").open("ab") as tutamac:
        bos = kilitle(tutamac)
        try:
            print((yuva / "cikis").read_text(encoding="ascii").strip())
        except FileNotFoundError:
            print("kayıp" if bos else "çalışıyor")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("islem", choices=("baslat", "kos", "durum"))
    p.add_argument("yuva", type=Path)
    p.add_argument("komut", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if a.islem == "baslat":
        baslat(a.yuva, a.komut)
    elif a.islem == "kos":
        kos(a.yuva, int(a.komut[0]), a.komut[1:])
    else:
        durum(a.yuva)


if __name__ == "__main__":
    main()
