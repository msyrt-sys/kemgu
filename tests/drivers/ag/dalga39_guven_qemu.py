from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys

from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.hazmat.primitives.asymmetric import ed25519

from cryptography import x509

sys.path[:0] = ["tests/drivers/kripto", "tests/qemu"]
from ag_arac_kahin import komut
from dalga12_kahin import boot, fsck
from dalga12_fat import Fat
from surec_imaj import imajlar
from surec_elf import derle
from surec_kahin import SurecConsole
from dalga39_x509_kahin import sertifika
from dalga39_pem_kahin import pem


def main():
    derleyici=sys.argv[1] if len(sys.argv)>1 else "build/kemgu"
    w=Path("build/t39g-"+Path(derleyici).name).resolve()
    w.mkdir(exist_ok=True)
    sistem = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    kullanici = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)))
    fabrika = pem(sertifika(sistem,None,True,1)[0])
    kok = pem(sertifika(kullanici,None,True,2)[0])
    leaf = pem(sertifika(kullanici,None,False,3)[0])
    kimlik = hashlib.sha256(x509.load_pem_x509_certificate(kok).public_bytes(Encoding.DER)).hexdigest()
    elf=w/"guven.elf"
    derle(derleyici,Path("test/kullanici/guven.kem"),elf)
    subprocess.run(["bash","test/bm_x86_uefi_harness.sh"],check=True,env={
        **os.environ,"UEFI_DERLEYICI":derleyici,"UEFI_CALISMA_DIZINI":str(w),
        "UEFI_YALNIZ_DERLE":"1","UEFI_KAYNAK":"test/ornekler/kem_os_x86_kabuk.kem"})
    usb,nvme,sata=imajlar(w,{"guven.elf":elf.read_bytes()},dosyalar={"ca.pem":kok,"yaprak.pem":leaf},guven_pem=fabrika)
    with boot(w,usb[0],nvme,sata) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)
        for cmd, durum, kelime in [
            ("guven listele",0,"Güven deposu CA sayısı 1"),
            ("guven ekle /diskler/usb0p2/veri/yaprak.pem",1,"CA sertifikası ekleyin"),
            ("guven ekle /diskler/usb0p2/veri/ca.pem",0,"Güven deposuna eklendi"),
            ("guven listele",0,"Güven deposu CA sayısı 2"),
        ]:
            sonuc=komut(c,cmd,sure=30)
            print(cmd,sonuc.decode(errors="replace"),flush=True)
            assert kelime.encode() in sonuc, sonuc
            assert re.search(rb"\[guven\.elf pid=\d+ cikis="+str(durum).encode()+rb"\]",sonuc), sonuc
        c.expected=c.output()
        c.shutdown()
    fsck(w,usb[1],"guven")
    assert x509.load_pem_x509_certificate(Fat(usb[1].read()).get(f"/.guven/{kimlik}.pem")).public_bytes(Encoding.DER) == x509.load_pem_x509_certificate(kok).public_bytes(Encoding.DER)


if __name__=="__main__":
    main()
