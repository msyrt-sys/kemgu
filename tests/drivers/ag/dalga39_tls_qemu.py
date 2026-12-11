"""Yerel OpenSSL ve gerçek x86 QEMU ile TLS 1.3 el sıkışması ve kayıtları."""

from pathlib import Path
from datetime import datetime, timezone
from contextlib import ExitStack
import time
import os
import re
import socket
import subprocess
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, ec, rsa
from cryptography.x509.oid import NameOID

sys.path.insert(0,"tests/qemu")
from ag_arac_kahin import komut
from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_elf import derle
from surec_kahin import SurecConsole
from dalga39_tls_kayit_kahin import dogrula


def ad(s):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,s)])


def sert(konu, yayinci, key, signer, serial, ca):
    b=(x509.CertificateBuilder().subject_name(ad(konu)).issuer_name(ad(yayinci)).public_key(key.public_key())
       .serial_number(serial).not_valid_before(datetime(2024,1,1,tzinfo=timezone.utc))
       .not_valid_after(datetime(2030,1,1,tzinfo=timezone.utc))
       .add_extension(x509.BasicConstraints(ca,None),True)
       .add_extension(x509.KeyUsage(True,False,False,False,False,ca,ca,False,False),True))
    if not ca:
        b=b.add_extension(x509.SubjectAlternativeName([x509.DNSName("dalga39.test")]),False)
    return b.sign(signer, None if isinstance(signer,ed25519.Ed25519PrivateKey) else hashes.SHA256()
                  ).public_bytes(serialization.Encoding.PEM)


def main():
    derleyici=sys.argv[1] if len(sys.argv)>1 else "build/kemgu"
    w=Path("build/t39p-"+Path(derleyici).name).resolve()
    w.mkdir(exist_ok=True)
    k = rsa.generate_private_key(public_exponent=65537,key_size=2048)
    ca = ec.derive_private_key(3981,ec.SECP256R1())
    root = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    (w/"web.pem").write_bytes(sert("web","ca",k,ca,1,False))
    (w/"ca.pem").write_bytes(sert("ca","root",ca,root,2,True))
    (w/"web.key").write_bytes(k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    sert_root=sert("root","root",root,root,3,True)
    kaynak=w/"tls_probe.kem"
    kaynak.write_bytes(Path(__file__).with_name("dalga39_tls_konuk.kem.in").read_bytes())
    elf=w/"tls_probe.elf"
    derle(derleyici,kaynak,elf)
    subprocess.run(["bash","test/bm_x86_uefi_harness.sh"],check=True,env={
        **os.environ,"UEFI_DERLEYICI":derleyici,"UEFI_CALISMA_DIZINI":str(w),
        "UEFI_YALNIZ_DERLE":"1","UEFI_KAYNAK":"test/ornekler/kem_os_x86_kabuk.kem"})
    usb,nvme,sata=imajlar(w,{"tls_probe.elf":elf.read_bytes()},guven_pem=sert_root)

    takimlar=(("TLS_AES_128_GCM_SHA256",4865,443),("TLS_CHACHA20_POLY1305_SHA256",4867,444))
    mac=bytes.fromhex("525400390008")
    pcap=w/"tls.pcap"
    with ExitStack() as kaynaklar:
        yonler=[]
        for takim, no, konuk_port in takimlar:
            with socket.socket() as dinle:
                dinle.bind(("127.0.0.1",0))
                port=dinle.getsockname()[1]
            gunluk=w/f"{no}.log"
            anahtar=w/f"{no}.keys"
            anahtar.unlink(missing_ok=True)
            f=kaynaklar.enter_context(gunluk.open("wb"))
            s=kaynaklar.enter_context(subprocess.Popen(["openssl","s_server","-tls1_3","-www","-accept",f"127.0.0.1:{port}",
                "-cert",str(w/"web.pem"),"-key",str(w/"web.key"),"-cert_chain",str(w/"ca.pem"),
                "-num_tickets","2","-ciphersuites",takim,"-alpn","http/1.1","-keylogfile",str(anahtar)],
                stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL))
            kaynaklar.callback(s.terminate)
            for _ in range(100):
                if b"ACCEPT" in gunluk.read_bytes():
                    break
                if s.poll() is not None:
                    raise RuntimeError(gunluk.read_bytes())
                time.sleep(0.02)
            else:
                raise RuntimeError(gunluk.read_bytes())
            yonler.append(f"guestfwd=tcp:10.0.2.100:{konuk_port}-cmd:nc -N 127.0.0.1 {port}")
        net=("-netdev",f"user,id=n0,restrict=on,{','.join(yonler)}","-device",f"e1000,id=nic0,netdev=n0,mac={mac.hex(':')}",
             "-object",f"filter-dump,id=pcap0,netdev=n0,file={pcap}")
        with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli="max,+rdrand") as (q,p,seri):
            c=SurecConsole(w,q,p,seri)
            c.run("ag ayarla 10.0.2.15/24 10.0.2.2",b"AG AYAR OK\n")
            for _, no, konuk_port in takimlar:
                sonuc=komut(c,f"tls_probe {konuk_port}",sure=45)
                print(sonuc.decode(errors="replace"),flush=True)
                assert f"TLS PROBE OK {no}".encode() in sonuc, sonuc
                assert re.search(rb"\[tls_probe\.elf pid=\d+ cikis=0\]",sonuc), sonuc
            c.expected=c.output()
            c.shutdown()
    for takim,no,konuk_port in takimlar:
        dogrula(pcap,w/f"{no}.keys",konuk_port,mac,takim)


if __name__=="__main__":
    main()
