"""Yalnız KEMGU QEMU istemcisi için kontrollü TLS 1.3 sunucu uçuşu."""

import hashlib
import hmac
import socketserver

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

HRR = bytes.fromhex("cf21ad74e59a6111be1d8c021e65b891c2a211167abb8c5e079e09e2c8a8339c")
COOKIE = b"dalga39-local-cookie"


def vektor(b, n):
    return len(b).to_bytes(n, "big")+b


def ileti(tur, b):
    return bytes([tur])+vektor(b,3)


def uzanti(tur,b):
    return tur.to_bytes(2,"big")+vektor(b,2)


def record(tur,b):
    return bytes([tur])+b"\x03\x03"+vektor(b,2)


def gecis(b, p, n):
    boy=int.from_bytes(b[p:p+n],"big")
    p+=n
    assert p+boy<=len(b),(p,boy,len(b))
    return b[p:p+boy],p+boy


def hello_al(f):
    h=f.read(5)
    assert h[0]==22,h
    b=f.read(int.from_bytes(h[3:5],"big"))
    assert b[0]==1 and int.from_bytes(b[1:4],"big")==len(b)-4
    sid,p=gecis(b,38,1)
    _,p=gecis(b,p,2)
    _,p=gecis(b,p,1)
    e,p=gecis(b,p,2)
    assert p==len(b)
    pay=None
    cerez=None
    p=0
    while p<len(e):
        t=int.from_bytes(e[p:p+2],"big")
        x,p=gecis(e,p+2,2)
        if t==51:
            assert x[2:6]==b"\x00\x1d\x00\x20"
            pay=x[6:]
        if t==44:
            cerez,_=gecis(x,0,2)
    assert pay and len(pay)==32
    return b,sid,pay,cerez


def extract(salt,key):
    return hmac.digest(salt,key,"sha256")


def expand(key,label,context,n):
    bilgi=n.to_bytes(2,"big")+vektor(b"tls13 "+label.encode(),1)+vektor(context,1)
    return extract(key,bilgi+b"\x01")[:n]


def digest(b):
    return hashlib.sha256(b).digest()


def aead(secret):
    return AESGCM(expand(secret,"key",b"",16)),expand(secret,"iv",b"",12)


def nonce(iv,i):
    return bytes(a^b for a,b in zip(iv,i.to_bytes(12,"big"),strict=True))


def sifreli(gcm,iv,i,tur,b):
    n=len(b)+17
    h=b"\x17\x03\x03"+n.to_bytes(2,"big")
    return h+gcm.encrypt(nonce(iv,i),b+bytes([tur]),h)


def mesaj(sid,r,e):
    return ileti(2,b"\x03\x03"+r+vektor(sid,1)+b"\x13\x01\x00"+vektor(e,2))


class TLSKahin(socketserver.StreamRequestHandler):
    def handle(self):
        assert self.client_address[0]=="127.0.0.1"
        self.request.settimeout(15)
        kip=self.server.kip
        try:
            self.ucus(kip)
        except Exception as e:
            self.server.hatalar.append(e)
            raise

    def ucus(self,kip):
        ch,sid,pay,cerez=hello_al(self.rfile)
        assert cerez is None
        ext=uzanti(43,b"\x03\x04")
        if kip in ("hrr-ayni-grup","hrr-taninmayan-grup"):
            grup=29 if kip=="hrr-ayni-grup" else 0xFE00
            hrr=mesaj(sid,HRR,ext+uzanti(51,grup.to_bytes(2,"big")))
            self.wfile.write(record(22,hrr))
            assert self.rfile.read(7)==record(21,b"\x02\x2f")
            assert self.rfile.read(1)==b""
            self.server.olculen.append(kip)
            return
        if kip=="hrr":
            hrr=mesaj(sid,HRR,ext+uzanti(44,vektor(COOKIE,2)))
            self.wfile.write(record(22,hrr))
            ch2,sid2,pay2,cerez=hello_al(self.rfile)
            assert sid2==sid and pay2==pay and cerez==COOKIE
            ch=ileti(254,digest(ch))+hrr+ch2
        k=x25519.X25519PrivateKey.generate()
        yay=k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
        sh=mesaj(sid,bytes(range(32)),ext+uzanti(51,b"\x00\x1d"+vektor(yay,2)))
        if kip=="baslik":
            self.wfile.write(b"\x16\x03\x01"+vektor(sh,2))
            assert self.rfile.read(7)==record(21,b"\x02\x2f")
            assert self.rfile.read(1)==b""
            self.server.olculen.append(kip)
            return
        self.wfile.write(record(22,sh))
        tr=ch+sh
        early=extract(bytes(32),bytes(32))
        el=extract(expand(early,"derived",digest(b""),32),k.exchange(x25519.X25519PublicKey.from_public_bytes(pay)))
        ss=expand(el,"s hs traffic",digest(tr),32)
        cs=expand(el,"c hs traffic",digest(tr),32)
        gcm,iv=aead(ss)
        ee=ileti(8,vektor(uzanti(16,b"\x00\x09\x08http/1.1"),2))
        der=self.server.yaprak
        sert=ileti(11,b"\0"+vektor(vektor(der,3)+b"\0\0",3))
        imzalayan=b" "*64+b"TLS 1.3, server CertificateVerify\0"+digest(tr+ee+sert)
        imza=self.server.anahtar.sign(imzalayan)
        if kip=="imza":
            imza=imza[:-1]+bytes([imza[-1]^1])
        cv=ileti(15,b"\x08\x07"+vektor(imza,2))
        fin=extract(expand(ss,"finished",b"",32),digest(tr+ee+sert+cv))
        if kip=="finished":
            fin=bytes([fin[0]^1])+fin[1:]
        fin=ileti(20,fin)
        kodlar={"imza":51,"finished":51,"ileti":10,"sira":20}
        if kip=="sira":
            self.wfile.write(sifreli(gcm,iv,1,22,sert)+sifreli(gcm,iv,0,22,ee))
        elif kip=="ileti":
            self.wfile.write(sifreli(gcm,iv,0,22,ileti(99,b"")))
        else:
            self.wfile.write(sifreli(gcm,iv,0,22,ee+sert+cv+fin))
        h=self.rfile.read(5)
        assert h[:3]==b"\x17\x03\x03",h
        boy=int.from_bytes(h[3:5],"big")
        b=self.rfile.read(boy)
        cg,civ=aead(cs)
        yanit=cg.decrypt(civ,b,h)
        if kip in ("hrr","keyupdate"):
            ozet=digest(tr+ee+sert+cv+fin)
            sonuc=extract(expand(cs,"finished",b"",32),ozet)
            assert yanit==ileti(20,sonuc)+b"\x16",yanit
            master=extract(expand(el,"derived",digest(b""),32),bytes(32))
            istemci=expand(master,"c ap traffic",ozet,32)
            sunucu=expand(master,"s ap traffic",ozet,32)
            if kip=="keyupdate":
                self.anahtar_yenile(istemci,sunucu)
            else:
                assert self.uygulama_al(istemci,0).startswith(b"GET / HTTP/1.1\r\n")
                gcm,iv=aead(sunucu)
                self.wfile.write(sifreli(gcm,iv,0,23,b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK"))
                assert self.uygulama_al(istemci,1)==b"\x01\x00\x15"
        else:
            assert yanit==bytes([2,kodlar[kip],21]),(kip,yanit)
            assert self.rfile.read(1)==b""
        self.server.olculen.append(kip)


    def uygulama_al(self, key, seq):
        h=self.rfile.read(5)
        assert len(h)==5 and h[0]==23,h
        b=self.rfile.read(int.from_bytes(h[3:5],"big"))
        gcm,iv=aead(key)
        return gcm.decrypt(nonce(iv,seq),b,h)

    def anahtar_yenile(self, istemci, sunucu):
        istek=self.uygulama_al(istemci,0)
        assert istek.startswith(b"GET / HTTP/1.1\r\n") and istek.endswith(b"\x17")
        gcm,iv=aead(sunucu)
        self.wfile.write(sifreli(gcm,iv,0,22,ileti(24,b"\x01")))
        assert self.uygulama_al(istemci,1)==ileti(24,b"\0")+b"\x16"
        istemci=expand(istemci,"traffic upd",b"",32)
        sunucu=expand(sunucu,"traffic upd",b"",32)
        gcm,iv=aead(sunucu)
        self.wfile.write(sifreli(gcm,iv,0,23,b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK"))
        assert self.uygulama_al(istemci,0)==b"\x01\x00\x15"
