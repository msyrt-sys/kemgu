"""ARM seri kabuğunun indir komutunu geri döngüdeki HTTPS ile doğrula."""
from contextlib import contextmanager
from pathlib import Path
import os
import argparse
import socketserver
import ssl
import subprocess
import sys
import threading
from http.server import ThreadingHTTPServer

sys.path[:0]=["tests/qemu","tools"]
from dalga39_https_qemu import DNS, HTTPS, IP, ALAN, YANLIS_ALAN, VERI
from dalga39_tls_qemu import sert
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from dalga12_imaj import ESP, DATA, gpt
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


@contextmanager
def ortak_islemci(cmd, psk):
    # KVM vCPU'su TX used.idx beklerken QEMU ağ iş parçacığı başka
    # çekirdekte sıra bekleyebilir. İkisini aynı çalıştırma kuyruğuna
    # al. Sunucular zaten ayrı iş parçacıklarında, maskeleri değişmez.
    if not (psk and 'kvm' in cmd and hasattr(os, 'sched_getaffinity')):
        yield
        return
    maske = sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {maske[os.getpid() % len(maske)]})
    try:
        yield
    finally:
        os.sched_setaffinity(0, maske)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    kip=p.add_mutually_exclusive_group()
    kip.add_argument("--sabotaj",action="store_true")
    kip.add_argument("--psk",action="store_true")
    kip.add_argument("--psk-sabotaj",action="store_true")
    kip.add_argument("--p256",action="store_true")
    a=p.parse_args()
    d=a.derleyici
    kip="psk-mut" if a.psk_sabotaj else "psk" if a.psk else "mut" if a.sabotaj else "p256" if a.p256 else "temel"
    w=Path(f"build/t39-arm-{Path(d).name}-{kip}").resolve()
    w.mkdir(exist_ok=True)
    kaynak=Path("build/kem_os_comb.kem")
    if a.sabotaj:
        kod=kaynak.read_text(encoding="utf-8")
        ilk=kod.index("işlev av_indir_bir(")
        son=kod.index("işlev av_indir(",ilk)
        indir=kod[ilk:son]
        once="iken yon<=5 {"
        assert indir.count(once)==1
        kaynak=w/"sabotaj.kem"
        kaynak.write_text(kod[:ilk]+indir.replace(once,"iken yon<=4 {")+kod[son:],encoding="utf-8")
    if a.psk_sabotaj:
        kod=kaynak.read_text(encoding="utf-8")
        once="ktls_depolu_kapat(&değişken s,bilet);"
        assert kod.count(once)==1
        kaynak=w/"sabotaj.kem"
        kaynak.write_text(kod.replace(once,"ktls_kapat(&değişken s);"),encoding="utf-8")
    imaj=derle(w,d,kaynak)
    kok=ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    yaprak=ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)))
    paket=sert("kok","kok",kok,kok,1,True)
    pem=w/"web.pem"
    pem.write_bytes(sert("web","kok",yaprak,kok,2,False))
    key=w/"web.key"
    key.write_bytes(yaprak.private_bytes(serialization.Encoding.PEM,
                    serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version=ctx.maximum_version=ssl.TLSVersion.TLSv1_3
    ctx.set_alpn_protocols(["http/1.1"])
    if a.p256:
        ctx.set_ecdh_curve("prime256v1")
    ctx.load_cert_chain(pem,key)
    esp=w/"esp.fat"
    data=w/"veri.fat"
    disk=w/"disk.img"
    dosyali_fat(esp,{"KEMGU":{"KOKLER.PEM":paket}})
    dosyali_fat(data,{"":{".kabukrc":b"echo ARM TLS HAZIR\n"}})
    gpt(disk,[(esp,0,ESP),(data,0,DATA)])
    _,(_,lba,_)=host_liste(disk)
    seri=w/"seri"
    with ThreadingHTTPServer(("127.0.0.1",0),HTTPS) as h, socketserver.TCPServer(("127.0.0.1",0),DNS) as dns:
        h.satirlar=[]
        h.yeniden=[]
        h.socket=ctx.wrap_socket(h.socket,server_side=True)
        sunucular=(h,dns)
        ts=[threading.Thread(target=x.serve_forever) for x in sunucular]
        for th in ts: th.start()
        try:
            yon=",".join(f"guestfwd=tcp:{IP}:{p}-cmd:nc -N 127.0.0.1 {s.server_address[1]}" for p,s in zip((443,53),sunucular))
            cmd=komut(["-netdev",f"user,id=n0,restrict=on,{yon}",
                "-device","virtio-net-device,netdev=n0,mac=52:54:00:39:00:16",
                "-m","384M","-display","none","-kernel",str(imaj),
                "-global","virtio-mmio.force-legacy=false",
                "-object","rng-random,id=r0,filename=/dev/urandom","-device","virtio-rng-device,rng=r0",
                "-rtc","base=2026-01-02T03:04:05",
                "-drive",f"file={disk},format=raw,if=none,id=d0","-device","virtio-blk-device,drive=d0",
                "-serial","stdio","-monitor","none"])
            with ortak_islemci(cmd, a.psk or a.psk_sabotaj), seri.open("wb") as f, \
                    qemu_ac(cmd,stdin=subprocess.PIPE,stdout=f) as p:
                c=ArmKabuk(seri,p)
                print(c.bekle(ISTEM).decode(errors="replace"),flush=True)
                print(c.komut(f"ag dns tcp {IP}"),flush=True)
                if a.psk or a.psk_sabotaj:
                    sonuc=c.komut("indir https://dalga39.test/oturum ilk.txt https://dalga39.test/oturum ikinci.txt")
                    assert sonuc.count(f"indir tamam {len(VERI)}".encode())==2,sonuc
                    assert h.yeniden==[False,True],("ARM PSK yeniden kullanım",h.yeniden)
                    c.komut("echo $?",b"0\n")
                for satir,bek,kod in (
                    (f"indir https://{ALAN}/yon gzip.txt",f"indir tamam {len(VERI)}",0),
                    (f"indir https://{ALAN}/ilk aralik.txt","indir tamam 241",0),
                    (f"indir --devam https://{ALAN}/aralik aralik.txt",f"indir tamam {len(VERI)}",0),
                    (f"indir https://{YANLIS_ALAN}/metin gecersiz.txt","Sertifika adı sunucu adıyla eşleşmiyor",1),
                    (f"indir -k https://{YANLIS_ALAN}/metin dogrulanmadi.txt","UYARI: TLS SERTİFİKA DOĞRULAMASI KAPALI",0),
                    (f"indir https://{ALAN}/dongu gecersiz.txt","indir yonlendirme siniri",1),
                ):
                    sure=45 if a.p256 and "/dongu " in satir else 12
                    b=c.komut(satir,sure=sure)
                    print(satir,b.decode(errors="replace"),flush=True)
                    assert bek.encode() in b,b
                    c.komut("echo $?",f"{kod}\n".encode())
        finally:
            for x,t in zip(sunucular,ts): x.shutdown(); t.join()
    fat=host_fat(disk,lba)
    if a.psk or a.psk_sabotaj:
        for ad in ("ilk.txt","ikinci.txt"):
            assert fat.get(ad)==VERI,ad
        print("ARM OpenSSL PSK: aynı kökende bilet kullanıldı",flush=True)
    for ad in ("gzip.txt","aralik.txt","dogrulanmadi.txt"):
        assert fat.get(ad)==VERI,ad
    assert sum(x[0]=="/metin" for x in h.satirlar)==1, h.satirlar
    assert sum(x[0]=="/dongu" for x in h.satirlar)==6, h.satirlar
    print("ARM HTTPS seri kabuk ve FAT birebir",flush=True)


if __name__=="__main__":
    main()
