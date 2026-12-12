"""Yerel OpenSSL ve gerçek x86 QEMU ile TLS 1.3 el sıkışması ve kayıtları."""

import argparse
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
from cryptography.x509 import ocsp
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
from dalga39_tls_sunucu_kahin import HRR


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


def tasiyici_sabotaji(w, once, sonra):
    ortak=Path("drivers/ag/tls_istemci.kem").read_text(encoding="utf-8")
    assert ortak.count(once)==1,once
    dosya=w/"tls_sabotaj.kem"
    dosya.write_text(ortak.replace(once,sonra),encoding="utf-8")
    modul="::".join(dosya.relative_to(Path.cwd()).with_suffix("").parts)
    tasiyici=w/"tls_tasiyici.kem"
    sarmal=Path("runtime/kullanici/x86_64/kem_tls.kem").read_text(encoding="utf-8")
    tasiyici.write_text(sarmal.replace("drivers::ag::tls_istemci",modul),encoding="utf-8")
    return tasiyici


def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("derleyici",nargs="?",default="build/kemgu")
    kip=arg.add_mutually_exclusive_group()
    kip.add_argument("--p256",action="store_true")
    kip.add_argument("--p256-sabotaj",action="store_true")
    kip.add_argument("--ocsp",action="store_true")
    kip.add_argument("--ocsp-sabotaj",action="store_true")
    a=arg.parse_args()
    derleyici=a.derleyici
    p256=a.p256 or a.p256_sabotaj
    ocsp_kipi=a.ocsp or a.ocsp_sabotaj
    etiket="p256" if p256 else "ocsp" if ocsp_kipi else "temel"
    w=Path(f"build/t39p_{Path(derleyici).name}_{etiket}_{int(a.p256_sabotaj or a.ocsp_sabotaj)}").resolve()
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
    tasiyici=None
    if a.p256_sabotaj:
        tasiyici=tasiyici_sabotaji(w,"eğer v.grup==TLS_P256 {","eğer v.grup==TLS_X25519 {")
    if a.ocsp_sabotaj:
        tasiyici=tasiyici_sabotaji(w,"s.ocsp=z.ocsp;","s.ocsp=[];")
    derle(derleyici,kaynak,elf,tls=tasiyici)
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
            ocsp_ayar=[]
            if ocsp_kipi:
                leaf=x509.load_pem_x509_certificate((w/"web.pem").read_bytes())
                issuer=x509.load_pem_x509_certificate((w/"ca.pem").read_bytes())
                ilk=datetime(2026,1,1,tzinfo=timezone.utc)
                son=datetime(2030,1,1,tzinfo=timezone.utc)
                iptal=no==4867
                durum=ocsp.OCSPCertStatus.REVOKED if iptal else ocsp.OCSPCertStatus.GOOD
                yanit=(ocsp.OCSPResponseBuilder().add_response(leaf,issuer,hashes.SHA1(),
                       durum,ilk,son,ilk if iptal else None,None)
                       .responder_id(ocsp.OCSPResponderEncoding.HASH,issuer).sign(ca,hashes.SHA256()))
                yol=w/f"{no}.ocsp.der"
                yol.write_bytes(yanit.public_bytes(serialization.Encoding.DER))
                ocsp_ayar=["-status_file",str(yol)]
            gunluk=w/f"{no}.log"
            anahtar=w/f"{no}.keys"
            anahtar.unlink(missing_ok=True)
            f=kaynaklar.enter_context(gunluk.open("wb"))
            s=kaynaklar.enter_context(subprocess.Popen(["openssl","s_server","-tls1_3","-www","-accept",f"127.0.0.1:{port}",
                "-cert",str(w/"web.pem"),"-key",str(w/"web.key"),"-cert_chain",str(w/"ca.pem"),
                "-num_tickets","2","-ciphersuites",takim,"-alpn","http/1.1","-keylogfile",str(anahtar),
                *(["-groups","P-256","-msg"] if p256 else []),*ocsp_ayar],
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
                if ocsp_kipi:
                    assert f"TLS OCSP 0 {int(no==4867)}".encode() in sonuc, ("OCSP bildirimi",sonuc)
                else:
                    assert b"TLS OCSP" not in sonuc,sonuc
                assert re.search(rb"\[tls_probe\.elf pid=\d+ cikis=0\]",sonuc), sonuc
            c.expected=c.output()
            c.shutdown()
    for takim,no,konuk_port in takimlar:
        dogrula(pcap,w/f"{no}.keys",konuk_port,mac,takim)
        if p256:
            iz=(w/f"{no}.log").read_text(encoding="utf-8",errors="replace")
            assert HRR[:8].hex(" ") in iz and iz.count("ClientHello")==2,iz[-1500:]


if __name__=="__main__":
    main()
