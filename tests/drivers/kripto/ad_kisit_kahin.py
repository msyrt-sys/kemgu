#!/usr/bin/env python3
"""X.509 NameConstraints: rastgele DNS kısıtlarında KEMGU ile OpenSSL kararını karşılaştır.

KEMGU yalnız bir yerde daha katıdır: yasak altağacın içine açılabilen joker ad reddedilir.
"""
from datetime import datetime, timezone
from pathlib import Path
import random
import subprocess
import sys
import tempfile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

KOK = Path(__file__).resolve().parents[3]
ANAHTAR = [ec.derive_private_key(6000+i, ec.SECP256R1()) for i in range(3)]
ILK, SON = datetime(2024, 1, 1, tzinfo=timezone.utc), datetime(2049, 1, 1, tzinfo=timezone.utc)
ADLAR = ['a.test', 'x.a.test', 'y.x.a.test', 'ba.test', 'b.test', '*.a.test', '*.x.a.test', 'X.A.Test']
TABANLAR = ['a.test', '.a.test', 'x.a.test', 'test', 'b.test', 'A.TEST', 'a.tes']


def sertifika(konu, yayinci, kime, kimden, seri, *uzanti):
    ad = lambda n: x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, n)])
    b = (x509.CertificateBuilder().subject_name(ad(konu)).issuer_name(ad(yayinci))
         .public_key(ANAHTAR[kime].public_key()).serial_number(seri).not_valid_before(ILK).not_valid_after(SON))
    for u, kritik in uzanti:
        b = b.add_extension(u, kritik)
    return b.sign(ANAHTAR[kimden], hashes.SHA256())


def ca(konu, kime, kimden, seri, kisit, kritik):
    u = [(x509.BasicConstraints(True, None), True)]
    if kisit:
        u.append((x509.NameConstraints(*[[x509.DNSName(t) for t in k] or None for k in kisit]), kritik))
    return sertifika(konu, 'kok', kime, kimden, seri, *u)


def joker_kati(adlar, yasak):
    return any(a.startswith('*.') and t.lower().endswith('.'+a[2:].lower()) for a in adlar for t in yasak)


def main():
    r = random.Random(5280)
    durumlar = [(kritik, [a], *k) for kritik in (False, True) for a in ADLAR[:6]
                for k in ((['a.test'], []), ([], ['x.a.test']), (['.a.test'], []))]
    durumlar += [(k, ['*.a.test'], i, [y]) for k in (False, True) for i in ([], ['test']) for y in ('x.a.test', '.x.a.test')]
    while len(durumlar) < 160:
        izin, yasak = (r.sample(TABANLAR, r.randrange(3)) for _ in range(2))
        if izin or yasak:
            durumlar.append((r.random() < .5, r.sample(ADLAR, r.randint(1, 3)), izin, yasak))
    der = lambda c: c.public_bytes(serialization.Encoding.DER).hex()
    pem = lambda c: c.public_bytes(serialization.Encoding.PEM)
    satir, beklenen = [], []
    say = {'ret': 0, 'kabul': 0, 'kati': 0}
    with tempfile.TemporaryDirectory(prefix='ad_kisit_', dir=KOK/'build') as d:
        d = Path(d)
        for i, (kritik, adlar, izin, yasak) in enumerate(durumlar):
            kokte = i % 3 == 2
            kisit = (izin, yasak)
            kok = ca('kok', 0, 0, 1, kisit if kokte else None, kritik)
            ara = ca('ara', 1, 0, 2, None if kokte else kisit, kritik)
            yaprak = sertifika('yaprak', 'ara', 2, 1, 3,
                               (x509.SubjectAlternativeName([x509.DNSName(a) for a in adlar]), False))
            for ad, c in (('k', kok), ('a', ara), ('y', yaprak)):
                (d/ad).write_bytes(pem(c))
            p = subprocess.run(['openssl', 'verify', '-CAfile', d/'k', '-untrusted', d/'a', d/'y'],
                               capture_output=True, text=True)
            kabul = p.returncode == 0
            assert kabul or 'subtree violation' in p.stderr+p.stdout, p.stderr
            if kabul and joker_kati(adlar, yasak):
                kabul = False
                say['kati'] += 1
            say['kabul' if kabul else 'ret'] += 1
            konuk = adlar[0].replace('*', 'q')
            satir.append(f'    dene("{der(kok)}","{der(ara)}","{der(yaprak)}","{konuk}");')
            beklenen.append((kabul, adlar, izin, yasak, kokte))
        assert min(say.values()) > 5, say
        # Kritik uzantıda desteklenmeyen ad türü ve bozuk altağaç sınırı.
        ip = x509.NameConstraints([x509.DirectoryName(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'z')]))], None)
        ara = sertifika('ara', 'kok', 1, 0, 2, (x509.BasicConstraints(True, None), True), (ip, True))
        satir.append(f'    dene("{der(ca("kok", 0, 0, 1, None, False))}","{der(ara)}","{der(yaprak)}","{konuk}");')
        beklenen.append((False, 'kritik directoryName', '', '', ''))
        # Her çağrı kendi işlevinde: yüzlerce uzun dizgi tek gövdede toplanmasın.
        govde = '\n'.join(f'işlev d{i}() {{\n{s}\n}}' for i, s in enumerate(satir))
        cagri = ''.join(f'    d{i}();\n' for i in range(len(satir)))
        (d/'kisit.kem').write_text(f'''kullan drivers::kripto::x509::{{ X509Sertifika, x509_ayristir }};
kullan drivers::kripto::x509_zincir::{{ x509_zincir_dogrula }};
işlev hane(c: tam32) -> tam32 {{ eğer c>=97 {{ ver c-87; }} ver c-48; }}
işlev oku(h: metin) -> Dizi<X509Sertifika> {{
    değişken b: Dizi<dtam8> = []; değişken i: tam32 = 0;
    iken i<metin_uzunluk(h) {{
        dizi_ekle(b,(hane(metin_bayt(h,i) olarak tam32)*16+hane(metin_bayt(h,i+1) olarak tam32)) olarak dtam8); i=i+2;
    }}
    eşleş x509_ayristir(b) {{ tamam(s) => {{ ver [s]; }} hata(e) => {{ yazdir(e); ver []; }} }}
}}
işlev dene(k: metin,a: metin,y: metin,ad: metin) {{
    değişken z = oku(y); için s: oku(a) {{ dizi_ekle(z,s); }}
    eşleş x509_zincir_dogrula(z,oku(k),ad,1767225600) {{ tamam(v) => {{ yazdir("KABUL"); }} hata(e) => {{ yazdir(e); }} }}
}}
{govde}
işlev main() -> tam32 {{
{cagri}    ver 0;
}}
''', encoding='utf-8')
        ll, elf = d/'k.ll', d/'k'
        with ll.open('wb') as f:
            subprocess.run([sys.argv[1], '--llvm', d/'kisit.kem'], stdout=f, check=True, cwd=KOK)
        subprocess.run(['clang', '-O1', '-Wno-override-module', ll, sys.argv[2], '-lm', '-lpthread', '-o', elf], check=True)
        cikti = subprocess.run([elf], capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(cikti) == len(beklenen), (len(cikti), len(beklenen), cikti[:4])
    for c, (kabul, *durum) in zip(cikti, beklenen):
        assert (c == 'KABUL') == kabul, (c, kabul, durum)
        assert kabul or 'ad kısıtına uymuyor' in c or 'kritik' in c, (c, durum)
    print('NameConstraints OpenSSL ile eşit:', len(beklenen), say)


if __name__ == '__main__':
    main()
