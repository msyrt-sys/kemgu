"""Ayrı Pcap ve OpenSSL keylog kullanarak yerel TLS test trafiğini çöz."""

from pathlib import Path
import sys

from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

sys.path.insert(0,"tests/qemu")
from pcap_oku import pcap_kayitlari, tcp_akimi
from dalga39_tls_sunucu_kahin import expand, nonce


def kayitlar(akim):
    i=0
    while i<len(akim):
        h=akim[i:i+5]
        assert len(h)==5,h
        i+=5
        n=int.from_bytes(h[3:5],"big")
        assert i+n<=len(akim),(i,n)
        yield h,akim[i:i+n]
        i+=n


def anahtar(s,takim):
    chacha=takim=="TLS_CHACHA20_POLY1305_SHA256"
    gcm=ChaCha20Poly1305 if chacha else AESGCM
    return gcm(expand(s,"key",b"",32 if chacha else 16)),expand(s,"iv",b"",12)


def coz(akim,handshake,app,takim):
    el_bitti=False
    gcm,iv=anahtar(handshake,takim)
    i=0
    birikim=b""
    uygulama=b""
    for h,b in kayitlar(akim):
        if h[0]!=23:
            continue
        duz=gcm.decrypt(nonce(iv,i),b,h).rstrip(b"\0")
        i+=1
        if not el_bitti:
            assert duz[-1]==22,duz[-1]
            birikim+=duz[:-1]
            while len(birikim)>=4:
                n=int.from_bytes(birikim[1:4],"big")
                if len(birikim)<n+4:
                    break
                if birikim[0]==20:
                    gcm,iv=anahtar(app,takim)
                    i=0; el_bitti=True
                birikim=birikim[n+4:]
        elif duz[-1]==23:
            uygulama+=duz[:-1]
        else:
            assert duz[-1] in (21,22),duz[-1]
    assert el_bitti and not birikim
    return uygulama


def dogrula(pcap,keylog,port,mac,takim):
    with Path(pcap).open("rb") as f:
        trafik=list(pcap_kayitlari(f))
    anahtarlar={}
    for satir in Path(keylog).read_text(encoding="ascii").splitlines():
        if satir.startswith("#"):
            continue
        ad,_,ham=satir.split()
        anahtarlar[ad]=bytes.fromhex(ham)
    sonuc=[]
    for giden,yontem in ((True,"CLIENT"),(False,"SERVER")):
        b=tcp_akimi(trafik,port,giden,mac)
        sonuc.append(coz(b,anahtarlar[f"{yontem}_HANDSHAKE_TRAFFIC_SECRET"],
                          anahtarlar[f"{yontem}_TRAFFIC_SECRET_0"],takim))
    assert sonuc[0].startswith(b"GET / HTTP/1.1\r\n"),sonuc[0]
    assert sonuc[1].startswith(b"HTTP/1.0 200 ok\r\n"),sonuc[1][:100]
    print(takim,"bağımsız Pcap ve OpenSSL keylog: GET ve HTTP yanıtı doğrulandı",flush=True)
