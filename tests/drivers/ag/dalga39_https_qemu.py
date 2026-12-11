"""Gerçek x86 QEMU HTTP+TLS istemcisi ve yerel Python HTTPS kâhini."""

import argparse
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import socketserver
import ssl
import struct
import subprocess
import sys
import threading

sys.path.insert(0, "tests/qemu")
from ag_arac_kahin import komut
from ag_es import dns_a_yanit
from dalga12_kahin import boot, fsck, screendump, wait_for
from dalga12_fat import Fat
from surec_imaj import imajlar
from surec_elf import derle
from surec_kahin import SurecConsole
from dalga39_tls_qemu import sert
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa

VERI = ("Güvenli HTTP üzerinden parça, gzip ve aralık.\n".encode() * 257)
PARCA = gzip.compress(VERI,mtime=0)
DUZ = "KEMGU güvenli\nAğaç, iş ve Türkçe\na < b\n".encode()
HTML = '<h1>KEMGU güvenli</h1><p data-x=">">Ağaç, <strong>iş</strong> ve Türkçe</p>a < b\n'.encode()
IP = "10.0.2.100"
ALAN = "dalga39.test"
YANLIS_ALAN = "yanlis.test"


class DNS(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        bas = self.rfile.read(2)
        if len(bas)!=2:
            return
        n, = struct.unpack("!H",bas)
        assert 12<n<=272,n
        q=self.rfile.read(n)
        assert q[12:-4] in (b"\x07dalga39\x04test\0",b"\x06yanlis\x04test\0"),q
        r=dns_a_yanit(q,bytes((10,0,2,100)),60)
        self.wfile.write(struct.pack("!H",len(r))+r)


class HTTPS(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"

    def do_GET(self):
        self.server.satirlar.append((self.path,self.headers.get("Range"),self.connection.cipher()[0]))
        if self.path=="/oturum":
            self.server.yeniden.append(self.connection.session_reused)
            self.close_connection=True
        if self.path in ("/yon", "/dongu"):
            self.send_response(302)
            self.send_header("Location", "/gzip" if self.path=="/yon" else "/dongu")
            self.send_header("Content-Length","0")
            self.end_headers()
            return
        if self.path=="/gzip":
            self.send_response(200)
            self.send_header("Transfer-Encoding","chunked")
            self.send_header("Content-Encoding","gzip")
            self.end_headers()
            for i in range(0,len(PARCA),71):
                p=PARCA[i:i+71]
                self.wfile.write(f"{len(p):x}\r\n".encode()+p+b"\r\n")
            self.wfile.write(b"0\r\nX-Test: tamam\r\n\r\n")
            return
        b={"/sayfa": HTML, "/duz": DUZ}.get(self.path, VERI)
        if self.path=="/ilk":
            b=b[:241]
        if self.path=="/aralik":
            assert self.headers.get("Range")=="bytes=241-"
            self.send_response(206)
            self.send_header("Content-Range",f"bytes 241-{len(b)-1}/{len(b)}")
            b=b[241:]
        else:
            self.send_response(200)
        self.send_header("Content-Length",str(len(b)))
        if self.close_connection:
            self.send_header("Connection","close")
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *args):
        pass


def metin_penceresi(c, q, w, komut_satiri):
    ilk=c.ser.stat().st_size
    c.input(komut_satiri)
    def pencere():
        gen, _, b=screendump(q.f,w/"metin.ppm",q.response)
        ust=(42*gen+70)*3
        alt=(327*gen+160)*3
        if b[ust:ust+3]!=bytes.fromhex("326fb2") or b[alt:alt+3]!=bytes.fromhex("72839a"):
            return False
        veri=b"".join(b[(y*gen+72)*3:(y*gen+552)*3] for y in range(72,136))
        return veri if veri.count(b"\xff\xff\xff")>=80 else False
    veri=wait_for(c.p,pencere,seconds=20)
    c.vurus("esc")
    cikis=wait_for(c.p,lambda: c.ser.read_bytes()[ilk:] if c.ser.read_bytes().endswith(b"KABUK_HAZIR\n") else None)
    assert re.search(rb"\[goster\.elf pid=\d+ cikis=0\]",cikis),cikis
    return veri


def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("derleyici",nargs="?",default="build/kemgu")
    kip=arg.add_mutually_exclusive_group()
    kip.add_argument("--psk",action="store_true")
    kip.add_argument("--psk-sabotaj",action="store_true")
    a=arg.parse_args()
    derleyici=a.derleyici
    psk=a.psk or a.psk_sabotaj
    w=Path(f"build/t39h_{Path(derleyici).name}_{int(psk)}_{int(a.psk_sabotaj)}").resolve()
    w.mkdir(exist_ok=True)
    leaf=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    mid=ec.derive_private_key(3991,ec.SECP256R1())
    root=ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    zincir=(sert("web","ara",leaf,mid,1,False),sert("ara","kok",mid,root,2,True))
    (w/"sunucu.pem").write_bytes(b"".join(zincir))
    parmaklar=[x509.load_pem_x509_certificate(p).fingerprint(hashes.SHA256()).hex().encode() for p in zincir]
    (w/"sunucu.key").write_bytes(leaf.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    kok=sert("kok","kok",root,root,3,True)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version=ctx.maximum_version=ssl.TLSVersion.TLSv1_3
    ctx.set_alpn_protocols(["http/1.1"])
    ctx.load_cert_chain(w/"sunucu.pem",w/"sunucu.key")
    elf=w/"indir.elf"
    tasiyici=None
    if a.psk_sabotaj:
        ortak=Path("drivers/ag/tls_istemci.kem").read_text(encoding="utf-8")
        once="değişken b: TlsBilet=s.bilet;"
        assert ortak.count(once)==1
        sabotaj=w/"tls_psk_sabotaj.kem"
        sonra="tls_bilet_sil(s.bilet); değişken b: TlsBilet=tls_bilet_bos();"
        sabotaj.write_text(ortak.replace(once,sonra),encoding="utf-8")
        modul="::".join(sabotaj.relative_to(Path.cwd()).with_suffix("").parts)
        sarmal=Path("runtime/kullanici/x86_64/kem_tls.kem").read_text(encoding="utf-8")
        tasiyici=w/"tls_tasiyici.kem"
        tasiyici.write_text(sarmal.replace("drivers::ag::tls_istemci",modul),encoding="utf-8")
    derle(derleyici,Path("test/kullanici/indir.kem"),elf,tls=tasiyici)
    araclar=[elf]
    if not psk:
        for ad in ("tls","goster"):
            arac=w/f"{ad}.elf"
            derle(derleyici,Path(f"test/kullanici/{ad}.kem"),arac)
            araclar.append(arac)
    subprocess.run(["bash","test/bm_x86_uefi_harness.sh"],check=True,env={
        **os.environ,"UEFI_DERLEYICI":derleyici,"UEFI_CALISMA_DIZINI":str(w),
        "UEFI_YALNIZ_DERLE":"1","UEFI_KAYNAK":"test/ornekler/kem_os_x86_kabuk.kem"})
    usb,nvme,sata=imajlar(w,{x.name:x.read_bytes() for x in araclar},guven_pem=kok)
    with ThreadingHTTPServer(("127.0.0.1",0),HTTPS) as s, socketserver.TCPServer(("127.0.0.1",0),DNS) as dns:
        s.satirlar=[]
        s.yeniden=[]
        s.socket=ctx.wrap_socket(s.socket,server_side=True)
        isci=[threading.Thread(target=x.serve_forever) for x in (s,dns)]
        for k in isci: k.start()
        try:
            fwd=",".join(f"guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {q}" for p,q in
                ((443,s.server_port),(444,s.server_port),(53,dns.server_address[1])))
            ag=("-netdev",f"user,id=n0,restrict=on,{fwd}","-device","e1000,netdev=n0")
            with boot(w,usb[0],nvme,sata,ag_aygitlari=ag,cpu_modeli="max,+rdrand") as (q,p,seri):
                c=SurecConsole(w,q,p,seri)
                c.run("ag ayarla 10.0.2.15/24 10.0.2.2",b"AG AYAR OK\n")
                c.run(f"ag dns tcp {IP}",f"DNS TCP {IP}\n".encode())
                if psk:
                    # İlk HTTP cevabı TCP'yi kapatır. İkinci bağlantı PSK ile kurulur.
                    cevap=komut(c,"indir https://dalga39.test/oturum ilk.txt https://dalga39.test/oturum ikinci.txt",sure=55)
                    assert cevap.count(f"indir tamam {len(VERI)}".encode())==2,cevap
                    assert s.yeniden==[False,True],("PSK yeniden kullanım",s.yeniden)
                    # 443 ve 444 aynı sunucuya gider, fakat bilet yalnız ilk kökene bağlıdır.
                    cevap=komut(c,"indir https://dalga39.test/oturum p443.txt https://dalga39.test:444/oturum p444.txt",sure=55)
                    assert cevap.count(f"indir tamam {len(VERI)}".encode())==2,cevap
                    assert s.yeniden[-2:]==[False,False],("PSK port kapsamı",s.yeniden)
                    cevap=komut(c,"indir -k https://yanlis.test/oturum atla1.txt https://yanlis.test/oturum atla2.txt",sure=55)
                    assert cevap.count(f"indir tamam {len(VERI)}".encode())==2,cevap
                    assert s.yeniden[-2:]==[False,False],("PSK doğrulamasız kip",s.yeniden)
                    print("OpenSSL PSK: aynı kökende yeniden kullanım, farklı port ve -k için tam el sıkışma",flush=True)
                else:
                    metin=komut(c,"kilavuz konu https-ve-sertifikalar",sure=55)
                    assert "HTTPS ve sertifikalar".encode() in metin,metin
                    assert b"indir --devam https://dalga39.test/aralik aralik.txt" in metin,metin
                    def dene(args, sonuc, kod=0):
                        cikti=komut(c,args,sure=55)
                        print(args,cikti.decode(errors="replace"),flush=True)
                        assert sonuc.encode() in cikti,cikti
                        assert re.search(rb"\[indir\.elf pid=\d+ cikis="+str(kod).encode()+rb"\]",cikti),cikti
                    dene("indir https://dalga39.test/yon gzip.txt",f"indir tamam {len(VERI)}")
                    dene("indir https://dalga39.test/ilk aralik.txt","indir tamam 241")
                    dene("indir --devam https://dalga39.test/aralik aralik.txt",f"indir tamam {len(VERI)}")
                    dene(f"indir https://{YANLIS_ALAN}/metin gecersiz.txt","Sertifika adı sunucu adıyla eşleşmiyor",1)
                    dene("indir -k https://yanlis.test/metin dogrulanmadi.txt","UYARI: TLS SERTİFİKA DOĞRULAMASI KAPALI")
                    dene(f"indir https://{ALAN}/dongu gecersiz.txt","indir hata -40",1)
                    cikti=komut(c,"tls dene dalga39.test",sure=55)
                    print(cikti.decode(errors="replace"),flush=True)
                    for sira in ("Sürüm TLS 1.3", "ALPN http/1.1", "Sunucunun sunduğu sertifika sayısı 2",
                                 "Konu web", "Yayıncı ara", "Konu ara", "Yayıncı kok"):
                        assert sira.encode() in cikti,cikti
                    assert re.search("Şifre takımı ".encode()+rb"TLS_(AES_128_GCM|CHACHA20_POLY1305)_SHA256",cikti),cikti
                    assert re.findall(rb"SHA-256 ([0-9a-f]{64})",cikti)==parmaklar,cikti
                    assert re.search(rb"\[tls\.elf pid=\d+ cikis=0\]",cikti),cikti
                    cikti=komut(c,f"tls dene {YANLIS_ALAN}",sure=55)
                    assert "Sertifika adı sunucu adıyla eşleşmiyor".encode() in cikti,cikti
                    assert re.search(rb"\[tls\.elf pid=\d+ cikis=1\]",cikti),cikti
                    dene("indir https://dalga39.test/duz duz.txt",f"indir tamam {len(DUZ)}")
                    dene("indir https://dalga39.test/sayfa sayfa.html",f"indir tamam {len(HTML)}")
                    duz=metin_penceresi(c,q,w,"goster --metin duz.txt")
                    html=metin_penceresi(c,q,w,"goster --html sayfa.html")
                    assert duz==html,"HTML ve düz metin pencere gövdesi farklı"
                    print("HTTPS çıktılarıyla QEMU metin ve HTML pencere gövdesi birebir",flush=True)
                c.expected=c.output()
                c.shutdown()
        finally:
            for x,k in zip((s,dns),isci): x.shutdown(); k.join()
    fsck(w,usb[1],"https")
    fat=Fat(usb[1].read())
    if psk:
        for ad in ("ilk.txt","ikinci.txt","p443.txt","p444.txt","atla1.txt","atla2.txt"):
            assert fat.get("/"+ad)==VERI,ad
    else:
        for ad in ("gzip.txt","aralik.txt","dogrulanmadi.txt"):
            assert fat.get("/"+ad)==VERI,ad
        assert fat.get("/duz.txt")==DUZ and fat.get("/sayfa.html")==HTML
        assert sum(x[0]=="/dongu" for x in s.satirlar)==6, s.satirlar


if __name__=="__main__":
    main()
