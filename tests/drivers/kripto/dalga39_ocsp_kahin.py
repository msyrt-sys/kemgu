"""Python/OpenSSL DER yanıtlarıyla OCSP kodu ve sertifika durumu kapısı."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import ocsp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ag"))
from dalga39_tls_qemu import sert


def ornekler():
    anahtar = ec.generate_private_key(ec.SECP256R1())
    yaprak = ec.generate_private_key(ec.SECP256R1())
    kok = x509.load_pem_x509_certificate(sert("kok", "kok", anahtar, anahtar, 1, True))
    uc = x509.load_pem_x509_certificate(sert("web", "kok", yaprak, anahtar, 2, False))
    ilk = datetime(2026, 1, 1, tzinfo=timezone.utc)
    son = datetime(2030, 1, 1, tzinfo=timezone.utc)
    for sayi, durum in enumerate((ocsp.OCSPCertStatus.GOOD, ocsp.OCSPCertStatus.REVOKED,
                                   ocsp.OCSPCertStatus.UNKNOWN)):
        yanit = (ocsp.OCSPResponseBuilder().add_response(
            uc, kok, hashes.SHA256(), durum, ilk, son, ilk if sayi == 1 else None, None)
                 .responder_id(ocsp.OCSPResponderEncoding.HASH, kok).sign(anahtar, hashes.SHA256()))
        der = yanit.public_bytes(serialization.Encoding.DER)
        yield der, 0, sayi
        yield der[:-1], -1, -1
    hata = ocsp.OCSPResponseBuilder.build_unsuccessful(ocsp.OCSPResponseStatus.TRY_LATER)
    yield hata.public_bytes(serialization.Encoding.DER), 3, -1
    yield bytes.fromhex("30030a0104"), -1, -1


def kos(sabotaj):
    with TemporaryDirectory(prefix="d39ocsp_", dir="build") as tmp:
        w = Path(tmp)
        modul = "drivers::kripto::ocsp"
        if sabotaj:
            p = w / "ocsp_sabotaj.kem"
            kod = Path("drivers/kripto/ocsp.kem").read_text(encoding="utf-8")
            once = "    ver 1;\n}\nişlev ocsp_tek("
            assert kod.count(once) == 1
            p.write_text(kod.replace(once, once.replace("ver 1;", "ver 2;")), encoding="utf-8")
            modul = "::".join(p.relative_to(Path.cwd()).with_suffix("").parts)
        kod = [f"kullan {modul}::{{ OcspRapor,ocsp_oku }};", """
işlev dene(b: Dizi<dtam8>,yanit: tam32,durum: tam32) -> mantıksal {
    eşleş ocsp_oku(b) {
        hata(e) => { ver yanit<0; }
        tamam(r) => {
            eğer r.yanit!=yanit { ver yanlış; }
            eğer durum<0 { ver dizi_boyut(r.durumlar)==0; }
            ver dizi_boyut(r.durumlar)==1 ve r.durumlar[0]==durum;
        }
    }
}
işlev main() -> tam32 {"""]
        for i, (b, k, d) in enumerate(ornekler(), 1):
            girdi = ",".join(f"{x} olarak dtam8" for x in b)
            kod.append(f"    eğer değil dene([{girdi}],{k},{d}) {{ ver {i}; }}")
        kod.append("    ver 0;\n}")
        p = w / "ocsp_test.kem"
        p.write_text("\n".join(kod), encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", p], check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sabotaj", action="store_true")
    kos(p.parse_args().sabotaj)
