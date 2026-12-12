#!/usr/bin/env python3
"""RSA, P-256 ve Ed25519 zincirleri için geçerli ve geçersiz OpenSSL örnekleri."""

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import tempfile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

ROOT = Path(__file__).resolve().parents[3]
ILK = datetime(2024, 1, 1, tzinfo=timezone.utc)
SON = datetime(2030, 1, 1, tzinfo=timezone.utc)


def ad(s):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, s)])


def yap(konu, yayinci, acik, imzalayan, ca, seri, *, son=SON, dns="*.dalga39.test", yol=None, ku_ca=None):
    ku_ca = ca if ku_ca is None else ku_ca
    imzalayan_ed = isinstance(imzalayan, ed25519.Ed25519PrivateKey)
    return (x509.CertificateBuilder().subject_name(ad(konu)).issuer_name(ad(yayinci))
            .public_key(acik.public_key()).serial_number(seri).not_valid_before(ILK)
            .not_valid_after(son).add_extension(x509.BasicConstraints(ca, yol), True)
            .add_extension(x509.KeyUsage(True, False, False, False, False, ku_ca, ku_ca, False, False), True)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(dns)]), False)
            .sign(imzalayan, None if imzalayan_ed else hashes.SHA256())
            .public_bytes(serialization.Encoding.DER))


def main():
    kok = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    ara = ec.derive_private_key(1234567, ec.SECP256R1())
    web = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    baska = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    sert = {
        "kok": yap("Kök", "Kök", kok, kok, True, 1, yol=1),
        "ara": yap("Ara", "Kök", ara, kok, True, 2, yol=0),
        "web": yap("Web", "Ara", web, ara, False, 3),
        "eski": yap("Web", "Ara", web, ara, False, 4, son=datetime(2025, 1, 1, tzinfo=timezone.utc)),
        "yalniz": yap("Web", "Web", web, web, False, 5),
        "yanlis": yap("Ara", "Kök", ara, baska, True, 6, yol=0),
        "degil": yap("Ara", "Kök", ara, kok, False, 7, ku_ca=True),
        "dar": yap("Kök", "Kök", kok, kok, True, 8, yol=0),
        "edkok": yap("Ed", "Ed", web, web, True, 9, yol=0),
        "edyaprak": yap("Web", "Ed", ara, web, False, 10),
        "dogrudan": yap("Web", "Kök", web, kok, False, 11),
    }
    satir = []
    for i, (ad_str, der) in enumerate(sert.items(), 1):
        satir.append(f'    eşleş x509_ayristir(hex("{der.hex()}")) {{')
        satir.append(f'        hata(e) => {{ yazdir_metin(e); ver {i}; }}')
        satir.append(f'        tamam(s) => {{ dizi_ekle({ad_str},s); }}')
        satir.append("    }")
    kurgu = [
        ("web", "ara", "kok", "A.Dalga39.Test.", ""),
        ("web", "ara", "kok", "yanlis.test", "Sertifika adı sunucu adıyla eşleşmiyor"),
        ("eski", "ara", "kok", "a.dalga39.test", "Sunucu sertifikasının süresi dolmuş veya henüz başlamamış"),
        ("yalniz", None, "kok", "a.dalga39.test", "Kendinden imzalı sertifika güvenilir değil"),
        ("web", "yanlis", "kok", "a.dalga39.test", "Ara sertifika imzası güvenilen kökle doğrulanamadı"),
        ("web", "degil", "kok", "a.dalga39.test", "Ara sertifika CA değil veya sertifika imzalama yetkisi yok"),
        ("web", "ara", "dar", "a.dalga39.test", "Sertifika zinciri CA yol sınırını aşıyor"),
        ("edyaprak", None, "edkok", "a.dalga39.test", ""),
        ("dogrudan", None, "kok", "a.dalga39.test", ""),
        ("web", "ara", "kok", "a.b.dalga39.test", "Sertifika adı sunucu adıyla eşleşmiyor"),
    ]
    for i, (leaf, mid, root, dns, hata) in enumerate(kurgu, 30):
        zincir = leaf if mid is None else f"[{leaf}[0],{mid}[0]]"
        satir.append(f'    eğer değil dene({zincir},{root},"{dns}","{hata}") {{ ver {i}; }}')
    satir.append('    eğer değil dene([web[0],ara[0],kok[0]],kok,"x.dalga39.test","") { ver 41; }')
    tanimlar = [f"    değişken {ad_str}: Dizi<X509Sertifika> = [];" for ad_str in sert]
    kaynak = Path(__file__).with_name("dalga39_zincir_test.kem.in").read_text(encoding="utf-8")
    kaynak = kaynak.replace("    // SERTIFIKALAR", "\n".join(tanimlar + satir))
    with tempfile.TemporaryDirectory(prefix="dalga39_zincir_", dir=ROOT / "build") as dizin:
        program = Path(dizin) / "dalga39_zincir_test.kem"
        program.write_text(kaynak, encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    print("X.509: 11 zincir senaryosu, ayrı Türkçe hata nedenleri; DNS joker sınırları")


if __name__ == "__main__":
    main()
