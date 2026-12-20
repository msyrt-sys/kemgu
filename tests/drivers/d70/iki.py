"""Geçici FAT diskleri ve seri soketle gerçek kabuk komutlarını sınar."""
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(KOK / yol) for yol in ('tests/drivers/uart', 'tests/qemu', 'tools')]
from dalga36_seri_qemu import bekle, qmp_baglan, HAZIR
from dalga36_pty_qemu import uefi_komutu, usb_hazirla
from calisma_dizini import calisma_dizini
from dalga43_surec import CEKIRDEK, cekirdek_derle
from ag_arm_derle import derle
from dalga12_fat import Fat
from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor
import os
import socket
import threading
import hashlib
from surec_imaj import dosyali_fat
from dalga12_imaj import DATA, gpt


@contextmanager
def kabuk(w, ad, komut, istem, fdler=()):
    soket = w / (ad + '.sock')
    with (w / (ad + '.log')).open('wb') as log, (w / (ad + '.err')).open('wb') as hata:
        p = subprocess.Popen([*komut, '-no-reboot', '-serial', f'unix:{soket},server=on,wait=on'],
                             stdout=hata, stderr=hata, pass_fds=fdler)
        try:
            with qmp_baglan(soket, p) as bag:
                bekle(bag, log, istem, 90)

                def calistir(s, beklenen, sure=30, hazir=None, *, dur=False):
                    bag.sendall(s.encode() + (b'\r' if istem == HAZIR else b'\n'))
                    if hazir is not None:
                        bekle(bag, log, b'GIZLI dinliyor ', 12)
                        hazir.set()
                    cikti = bekle(bag, log, beklenen.encode() if dur else istem, sure)
                    assert beklenen.encode() in cikti, (s, cikti[-300:])
                    print(ad, s[:40], "OK", flush=True)
                    return cikti
                yield calistir
        finally:
            p.terminate()
            p.wait(timeout=10)


def x86(w, disk, cpu):
    return ['qemu-system-x86_64', *uefi_komutu(w), '-cpu', cpu, '-device', 'qemu-xhci,id=x',
            '-drive', f'file={disk},if=none,id=boot,format=raw',
            '-device', 'usb-storage,bus=x.0,drive=boot,bootindex=1']


def arm(imaj, disk, cpu):
    return ['qemu-system-aarch64', '-accel', 'tcg', '-M', 'virt,gic-version=2', '-cpu', cpu,
            '-display', 'none', '-kernel', imaj, '-global', 'virtio-mmio.force-legacy=false',
            '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0']


def iki(w, imaj):
    veri = os.urandom(1048576)
    # JDK anahtarları yalnız bu iki geçici imajda kullanılır.
    def kimlik():
        b = subprocess.check_output(["java", "tools/gizli/Hibrit.java", "ornek-kimlik"])
        assert len(b) == 1984
        return b[:32], b[32:]

    xi, xp = kimlik()
    yi, yp = kimlik()
    sol = {"kimlik.bin": xi, "es.pub": yp}
    sag = {"kimlik.bin": yi, "es.pub": xp, "alindi.bin": bytes(len(veri))}
    esp, disk = usb_hazirla(w, {}, dosyalar={"ornek.bin": veri}, ek_dizinler={"gizli": sol})
    dosyali_fat(w/"sag.fat", {"gizli": sag})
    hedef, = gpt(w/"sag.img", [(w/"sag.fat", 0, DATA)])
    with ExitStack() as yigin:
        u, v = socket.socketpair()
        yigin.enter_context(u)
        yigin.enter_context(v)

        def ag(s, model, no):
            return ["-netdev", f"socket,id=n,fd={s.fileno()}", "-device",
                    f"{model},netdev=n,mac=52:54:00:70:00:0{no}"]
        x = x86(w, esp.disk, "max") + ag(u, "e1000", 1)
        y = arm(imaj, hedef.disk, "max") + ag(v, "virtio-net-device", 2)
        g = yigin.enter_context(kabuk(w, "sol", x, HAZIR, (u.fileno(),)))
        a = yigin.enter_context(kabuk(w, "sag", y, b"kemgu> ", (v.fileno(),)))
        havuz = yigin.enter_context(ThreadPoolExecutor(1))
        g("ag ayarla 192.0.2.1/24 192.0.2.2", "AG AYAR OK")
        a("ag ayarla 192.0.2.2/24 192.0.2.1", "AG AYAR OK")
        g("bagla --yazilabilir usb0p2", "KABUK_HAZIR")
        for uc, rol, yol, pk, fat in ((g, "a", "/diskler/usb0p2", yp, disk), (a, "b", "", xp, hedef)):
            uc("gizli guven ekle es "+yol+"/gizli/es.pub", hashlib.sha256(pk).hexdigest())
            assert Fat(fat.read()).get("/GIZLI/guven.bin") == pk+b"es"
            uc("gizli --kip hibrit "+rol, "GIZLI secildi hibrit "+rol)
        for ad, kaynak, ham, hedef_ad in [
                ("gonder", "Merhaba", b"Merhaba", "mesaj.txt"),
                ("dosya", "/diskler/usb0p2/veri/ornek.bin", veri, "alindi.bin")]:
            hazir = threading.Event()
            gelecek = havuz.submit(a, "gizli dinle 6600", f"GIZLI alindi {len(ham)}", 240, hazir)
            assert hazir.wait(20), "ARM dinlemeye başlamadı"
            g(f"gizli {ad} 192.0.2.2 6600 {kaynak}", f"GIZLI gonderildi {len(ham)}", 240)
            gelecek.result()
            for uc in (a, g):
                uc("gizli durum", f"GIZLI sira ret neden {1+(len(ham)+1023)//1024} 0 0")
            assert Fat(hedef.read()).get("/GIZLI/"+hedef_ad) == ham
            print("Hibrit FAT OK", len(ham), flush=True)


if __name__ == "__main__":
    with calisma_dizini(prefix="iki70-") as tmp:
        w = Path(tmp)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        imaj = derle(w / "arm", Path(sys.argv[1]), Path("build/kem_os_comb.kem"))
        iki(w, imaj)
