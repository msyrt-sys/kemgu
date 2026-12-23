"""İki TLS 1.3 takımıyla 8 MiB aktarımı ve konuk aşamalarını ölç."""

import argparse
from contextlib import ExitStack, contextmanager
from hashlib import sha256
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from dalga37_olcum import BOY, girdi
from dalga39_https_qemu import ALAN, IP, DNS, sert, boot, fsck, Fat, derle, imajlar, komut, SurecConsole
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

TAKIMLAR = (
    ("TLS_AES_128_GCM_SHA256", 4865, 443),
    ("TLS_CHACHA20_POLY1305_SHA256", 4867, 444),
)
TLS = Path("drivers/ag/tls_istemci.kem")
TLS_MODUL = "drivers::ag::tls_istemci"
X86_TLS = Path("runtime/kullanici/x86_64/kem_tls.kem")
ARM = Path(__file__).with_name("dalga39_https_olcum_konuk.kem.in")
ZAMAN = """
işlev tls_olcum_sayac(s: &KtlsOturum) -> tam64 {
    değişken oku: işlev() -> tam64=s.tasiyici.sayac;
    ver oku();
}
küresel değişken tls_olcum_ilk: tam64=0;
küresel değişken tls_olcum_ag: tam64=0;
küresel değişken tls_olcum_sifre: tam64=0;
küresel değişken tls_olcum_kopya: tam64=0;

genel işlev tls_olcum_baslat(simdi: tam64) { güvensiz {
    tls_olcum_ag=0; tls_olcum_sifre=0; tls_olcum_kopya=0;
    tls_olcum_ilk=simdi;
} }

işlev tls_olcum_ekle(tur: tam32,ilk: tam64,son: tam64) { güvensiz {
    değişken sure: tam64=son-ilk;
    eğer tur==0 { tls_olcum_ag=tls_olcum_ag+sure; }
    değilse eğer tur==1 { tls_olcum_sifre=tls_olcum_sifre+sure; }
    değilse { tls_olcum_kopya=tls_olcum_kopya+sure; }
} }

genel işlev tls_olcum_rapor(simdi: tam64) -> metin { güvensiz {
    değişken m: metin=metin_birlestir("TLS_OLCUM ",tam_metin(simdi-tls_olcum_ilk));
    m=metin_birlestir(m,metin_birlestir(" ",tam_metin(tls_olcum_ag)));
    m=metin_birlestir(m,metin_birlestir(" ",tam_metin(tls_olcum_sifre)));
    ver metin_birlestir(m,metin_birlestir(" ",tam_metin(tls_olcum_kopya)));
} }
"""
X86_SAYAC = """
çıplak işlev tls_olcum_x86_sayac() -> tam64 {
    değişken alt: dtam32=0;
    değişken ust: dtam32=0;
    güvensiz {
        satıriçi_asm { mimari: x86_64 şablon: r#"lfence
        rdtsc"# çıktı("={eax}",&alt) çıktı("={edx}",&ust) bozulan("~{memory}") }
    }
    ver ((ust olarak tam64)<<32)|(alt olarak tam64);
}
"""


def degistir(kod, once, sonra):
    assert kod.count(once) == 1, once
    return kod.replace(once, sonra)


def kaynak(sabotaj):
    kod = TLS.read_text(encoding="utf-8")
    kod = degistir(kod, "genel yapı KtlsTasiyici {",
                   "genel yapı KtlsTasiyici {\n    genel sayac: işlev() -> tam64;")
    if sabotaj:
        kod = degistir(kod, "ktls_ham_koy(s.temiz_adres+(i olarak tam64),r.bayt[i] olarak tam32);",
                       "değişken v: tam32=r.bayt[i] olarak tam32;\n"
                       "                eğer i==8192 { v=v^1; }\n"
                       "                ktls_ham_koy(s.temiz_adres+(i olarak tam64),v);")
    kod = degistir(kod, "değişken boy: tam64=oku(s.fd,s.adres+i,k);",
                   "değişken ilk: tam64=tls_olcum_sayac(s);\n"
                   "        değişken boy: tam64=oku(s.fd,s.adres+i,k);\n"
                   "        tls_olcum_ekle(0,ilk,tls_olcum_sayac(s));")
    kod = degistir(kod, "eşleş tls_kayit_ac(&değişken s.gelen,h,b) {",
                   "değişken ilk: tam64=tls_olcum_sayac(s);\n"
                   "            değişken cozum: sonuç<TlsKayit,metin> = tls_kayit_ac(&değişken s.gelen,h,b);\n"
                   "            tls_olcum_ekle(1,ilk,tls_olcum_sayac(s));\n"
                   "            eşleş cozum {")
    kod = degistir(kod, "ver tamam(ktls_kopya(s.adres,n));",
                   "değişken ilk: tam64=tls_olcum_sayac(s);\n"
                   "    değişken kopya: Dizi<dtam8> = ktls_kopya(s.adres,n);\n"
                   "    tls_olcum_ekle(2,ilk,tls_olcum_sayac(s));\n    ver tamam(kopya);")
    kod = degistir(kod, "s.uygulama_boy=n;", "tls_olcum_ekle(2,ilk,tls_olcum_sayac(s));\n            s.uygulama_boy=n;")
    kod = degistir(kod, "değişken n: tam32=dizi_boyut(r.bayt);",
                   "değişken ilk: tam64=tls_olcum_sayac(s);\n            değişken n: tam32=dizi_boyut(r.bayt);")
    return kod + ZAMAN


@contextmanager
def sunucu(w, takim):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = w / f"{takim}.log"
    with log.open("wb") as f, subprocess.Popen(
        ["openssl", "s_server", "-tls1_3", "-HTTP", "-accept", f"127.0.0.1:{port}",
         "-cert", "web.pem", "-key", "web.key", "-num_tickets", "0",
         "-alpn", "http/1.1", "-ciphersuites", takim],
        cwd=w, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
    ) as p:
        try:
            for _ in range(100):
                if b"ACCEPT" in log.read_bytes():
                    break
                assert p.poll() is None, log.read_bytes()
                sleep(0.02)
            else:
                raise RuntimeError(log.read_bytes())
            yield port
        finally:
            if p.poll() is None:
                p.terminate()


def bildir(mimari, derleyici, takim, seri, sure, ozet):
    m = re.search(rb"TLS_OLCUM (\d+) (\d+) (\d+) (\d+)", seri)
    assert m, seri
    toplam, ag, aead, kopya = map(int, m.groups())
    assert toplam > 0 and ag > 0 and aead > 0 and kopya > 0
    assert ag + aead + kopya <= toplam, m.groups()
    print(f"HTTPS {mimari} {Path(derleyici).name} {takim}: {BOY} bayt {sure:.3f} sn "
          f"{8/sure:.3f} MiB/sn; ağ %{100*ag/toplam:.1f} AEAD %{100*aead/toplam:.1f} "
          f"kopya %{100*kopya/toplam:.1f}; SHA-256 {ozet}", flush=True)


def olcum_modulu(w, sabotaj):
    yol = w / "tls_olcum.kem"
    yol.write_text(kaynak(sabotaj), encoding="utf-8")
    return "::".join(yol.relative_to(Path.cwd()).with_suffix("").parts)


def x86(w, derleyici, net, kok, ozet, sabotaj):
    import socketserver
    from threading import Thread

    modul = olcum_modulu(w, sabotaj)
    tls = w / "tasiyici.kem"
    sarmal = degistir(X86_TLS.read_text(encoding="utf-8"), TLS_MODUL, modul)
    sarmal = degistir(sarmal, "KtlsTasiyici {", "KtlsTasiyici {sayac:tls_olcum_x86_sayac,")
    tls.write_text(sarmal, encoding="utf-8")
    indir = (f"kullan {modul}::{{ tls_olcum_baslat,tls_olcum_rapor }};\n"
             + Path("test/kullanici/indir.kem").read_text(encoding="utf-8") + X86_SAYAC)
    # İndir artık sertifika hata metnini de aynı modülden alıyor.
    # Taşıyıcı ve uygulama tek bir ölçümlü tür tanımı görmeli.
    indir = degistir(indir, TLS_MODUL, modul)
    indir = degistir(indir, "değişken n: tam64=kh_indir_kip",
                     "tls_olcum_baslat(tls_olcum_x86_sayac());\n        değişken n: tam64=kh_indir_kip")
    indir = degistir(indir, 'kag_satir(metin_birlestir("indir tamam "',
                     'kag_satir(tls_olcum_rapor(tls_olcum_x86_sayac()));\n        kag_satir(metin_birlestir("indir tamam "')
    komut_kaynak = w / "indir.kem"
    komut_kaynak.write_text(indir, encoding="utf-8")
    elf = w / "indir.elf"
    derle(derleyici, komut_kaynak, elf, tls=tls)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_DERLEYICI": derleyici, "UEFI_CALISMA_DIZINI": str(w),
        "UEFI_YALNIZ_DERLE": "1", "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem"})
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()}, guven_pem=kok)
    olcumler = []
    with socketserver.TCPServer(("127.0.0.1", 0), DNS) as dns:
        isci = Thread(target=dns.serve_forever)
        isci.start()
        try:
            net = f"{net},guestfwd=tcp:{IP}:53-cmd:nc 127.0.0.1 {dns.server_address[1]}"
            ag = ("-netdev", net, "-device", "e1000,netdev=n0")
            with boot(w, usb[0], nvme, sata, ag_aygitlari=ag, cpu_modeli="max,+rdrand") as (q, p, seri):
                c = SurecConsole(w, q, p, seri)
                c.run("ag ayarla 10.0.2.15/24 10.0.2.2", b"AG AYAR OK\n")
                c.run(f"ag dns tcp {IP}", f"DNS TCP {IP}\n".encode())
                for takim, _, port in TAKIMLAR:
                    ilk = monotonic()
                    cikti = komut(c, f"indir https://{ALAN}:{port}/veri V{port}.BIN", sure=300)
                    assert f"indir tamam {BOY}".encode() in cikti, cikti
                    assert re.search(rb"\[indir\.elf pid=\d+ cikis=0\]", cikti), cikti
                    olcumler.append((takim, port, cikti, monotonic()-ilk))
                c.expected = c.output()
                c.shutdown()
        finally:
            dns.shutdown()
            isci.join()
    fsck(w, usb[1], "https-olcum")
    fat = Fat(usb[1].read())
    for takim, port, cikti, sure in olcumler:
        veri = fat.get(f"/V{port}.BIN")
        assert len(veri) == BOY and sha256(veri).hexdigest() == ozet, ("FAT gövdesi", takim)
        bildir("x86_64", derleyici, takim, cikti, sure, ozet)


def arm(w, derleyici, net, kok_der, ozet, sabotaj):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kripto"))
    from dalga36_kripto_kahin import arm_komutu

    modul = olcum_modulu(w, sabotaj)
    cekirdek = w / "cekirdek_girdi.kem"
    birlesik = degistir(Path("build/kem_os_comb.kem").read_text(encoding="utf-8"), TLS_MODUL, modul)
    birlesik = degistir(birlesik, "KtlsTasiyici {", "KtlsTasiyici {sayac:arm_ag_sayac,")
    cekirdek.write_text(birlesik, encoding="utf-8")
    dizi = ",".join(f"{x} olarak dtam8" for x in kok_der)
    konuk = ARM.read_text(encoding="utf-8").replace("@KOK_DER@", dizi)
    kod = w / "konuk.kem"
    kod.write_text(f"kullan {modul}::{{ tls_olcum_baslat,tls_olcum_rapor }};\n" + konuk, encoding="utf-8")
    argv = arm_komutu(w, derleyici, kod, cekirdek_yolu=cekirdek)
    argv += ["-display", "none", "-monitor", "none", "-serial", "stdio",
             "-netdev", net, "-device", "virtio-net-device,netdev=n0",
             "-global", "virtio-mmio.force-legacy=false", "-rtc", "base=2026-01-02T03:04:05",
             "-object", "rng-random,id=r0,filename=/dev/urandom", "-device", "virtio-rng-device,rng=r0"]
    r = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True, timeout=600)
    (w / "seri.log").write_bytes(r.stdout)
    assert "HTTPS ARM ÇIKIŞ 0".encode() in r.stdout, r.stdout[-4000:]
    olcumler = re.findall(rb"(TLS_OLCUM [^\r\n]+).*?HTTPS ARM OK (\d+)", r.stdout, re.S)
    assert [int(k) for _, k in olcumler] == [4865, 4867], r.stdout[-4000:]
    frekans = re.search("TLS_SAYAÇ_HZ ".encode() + rb"(\d+)", r.stdout)
    assert frekans and int(frekans[1]) > 0, r.stdout[-4000:]
    for (takim, _, _), (cikti, _) in zip(TAKIMLAR, olcumler, strict=True):
        sure = int(cikti.split()[1]) / int(frekans[1])
        bildir("arm64", derleyici, takim, cikti, sure, ozet)


def kos(mimari, derleyici, sabotaj):
    veri = girdi()
    ozet = sha256(veri).hexdigest()
    with TemporaryDirectory(prefix="t39o_", dir=Path("build").resolve()) as tmp, ExitStack() as es:
        w = Path(tmp)
        (w / "veri").write_bytes(f"HTTP/1.1 200 OK\r\nContent-Length: {BOY}\r\nConnection: close\r\n\r\n".encode() + veri)
        kok_anahtar = ed25519.Ed25519PrivateKey.generate()
        yaprak = ed25519.Ed25519PrivateKey.generate()
        kok = sert("kok", "kok", kok_anahtar, kok_anahtar, 1, True)
        (w / "web.pem").write_bytes(sert("web", "kok", yaprak, kok_anahtar, 2, False))
        (w / "web.key").write_bytes(yaprak.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        portlar = ((konuk_port, es.enter_context(sunucu(w, takim))) for takim, _, konuk_port in TAKIMLAR)
        net = "user,id=n0,restrict=on," + ",".join(
            f"guestfwd=tcp:{IP}:{k}-cmd:nc -N 127.0.0.1 {p}" for k, p in portlar)
        if mimari == "arm64":
            arm(w, derleyici, net, x509.load_pem_x509_certificate(kok).public_bytes(serialization.Encoding.DER), ozet, sabotaj)
        else:
            x86(w, derleyici, net, kok, ozet, sabotaj)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mimari", choices=("x86_64", "arm64"))
    p.add_argument("derleyici")
    p.add_argument("--sabotaj", action="store_true")
    a = p.parse_args()
    kos(a.mimari, a.derleyici, a.sabotaj)
