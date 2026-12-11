"""TLS 1.3 uyarıları ve HelloRetryRequest'i gerçek QEMU TCP bağlantısında sınar."""

from pathlib import Path
import os
import re
import socketserver
import ssl
import subprocess
import sys
import threading
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

sys.path.insert(0,"tests/qemu")
from ag_arac_kahin import komut
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar
from surec_elf import derle
from surec_kahin import SurecConsole
from dalga39_tls_qemu import sert
from dalga39_tls_sunucu_kahin import TLSKahin

IP = "10.0.2.100"


class EskiTLS(socketserver.BaseRequestHandler):
    def handle(self):
        assert self.client_address[0]=="127.0.0.1"
        self.request.settimeout(15)
        try:
            with self.server.ctx.wrap_socket(self.request,server_side=True):
                raise AssertionError("İstemci TLS 1.2'yi kabul etti")
        except ssl.SSLError as e:
            self.server.hatalar.append(e.reason)


def main():
    d=sys.argv[1] if len(sys.argv)>1 else "build/kemgu"
    w=Path("build/t39n-"+Path(d).name).resolve()
    w.mkdir(exist_ok=True)
    leaf=ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)))
    root=ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    leaf_pem=sert("web","kok",leaf,root,1,False)
    leaf_der=x509.load_pem_x509_certificate(leaf_pem).public_bytes(serialization.Encoding.DER)
    kok=sert("kok","kok",root,root,2,True)
    (w/"web.pem").write_bytes(leaf_pem)
    (w/"web.key").write_bytes(leaf.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    k=w/"tls_probe.kem"
    k.write_bytes(Path(__file__).with_name("dalga39_tls_konuk.kem.in").read_bytes())
    elf=w/"tls_probe.elf"
    derle(d,k,elf)
    subprocess.run(["bash","test/bm_x86_uefi_harness.sh"],check=True,env={
        **os.environ,"UEFI_DERLEYICI":d,"UEFI_CALISMA_DIZINI":str(w),
        "UEFI_YALNIZ_DERLE":"1","UEFI_KAYNAK":"test/ornekler/kem_os_x86_kabuk.kem"})
    usb,nvme,sata=imajlar(w,{elf.name:elf.read_bytes()},guven_pem=kok)
    with (
        socketserver.TCPServer(("127.0.0.1",0),TLSKahin) as s,
        socketserver.TCPServer(("127.0.0.1",0),EskiTLS) as eski,
    ):
        s.hatalar=[]; s.olculen=[]; s.yaprak=leaf_der; s.anahtar=leaf
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version=ctx.maximum_version=ssl.TLSVersion.TLSv1_2
        # TLS 1.2 ECDSA/RSA ciphers desteklenir, istemci sürümü başlatamaz.
        ctx.load_cert_chain(w/"web.pem",w/"web.key")
        eski.ctx=ctx; eski.hatalar=[]
        sunucular=[s,eski]
        isci=[threading.Thread(target=x.serve_forever) for x in sunucular]
        for i in isci: i.start()
        try:
            fwd=",".join(f"guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {x.server_address[1]}" for p,x in zip((443,444),sunucular))
            net=("-netdev",f"user,id=n0,restrict=on,{fwd}","-device","e1000,netdev=n0")
            with boot(w,usb[0],nvme,sata,ag_aygitlari=net,cpu_modeli="max,+rdrand") as (q,p,seri):
                c=SurecConsole(w,q,p,seri)
                c.run("ag ayarla 10.0.2.15/24 10.0.2.2",b"AG AYAR OK\n")
                kipler=[
                    ("hrr",0,"TLS PROBE OK 4865"),
                    ("hrr-ayni-grup",4,"HelloRetryRequest geçersiz anahtar grubu"),
                    ("hrr-taninmayan-grup",4,"HelloRetryRequest geçersiz anahtar grubu"),
                    ("imza",4,"TLS CertificateVerify imzası geçersiz"),
                    ("finished",4,"TLS Finished doğrulanamadı"),
                    ("ileti",4,"TLS beklenmeyen el sıkışması iletisi"),
                    ("sira",4,"AES-GCM etiket doğrulanamadı"),
                    ("baslik",4,"TLS kayıt sürümü geçersiz"),
                ]
                for kip, rc, bek in kipler:
                    s.kip=kip
                    sonuc=komut(c,"tls_probe 443",sure=45)
                    print(kip,sonuc.decode(errors="replace"),flush=True)
                    assert bek.encode() in sonuc,sonuc
                    assert re.search(rb"\[tls_probe\.elf pid=\d+ cikis="+str(rc).encode()+rb"\]",sonuc),sonuc
                    wait_for(p,lambda:kip in s.olculen or s.hatalar,seconds=5)
                    assert not s.hatalar,s.hatalar
                sonuc=komut(c,"tls_probe 444",sure=45)
                assert b"TLS 1.3 desteklenmiyor" in sonuc,sonuc
                print("TLS 1.2:",sonuc.decode(errors="replace"),flush=True)
                c.expected=c.output()
                c.shutdown()
        finally:
            for x,i in zip(sunucular,isci): x.shutdown(); i.join()
    assert s.olculen==[k[0] for k in kipler],s.olculen
    assert eski.hatalar==["UNSUPPORTED_PROTOCOL"],eski.hatalar


if __name__=="__main__":
    main()
