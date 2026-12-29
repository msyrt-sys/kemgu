"""Geçici, bağımsız iki TLS kimliği. Kullanıcı anahtarlığına erişmez."""
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'qemu'))
from konak167 import arac, atla


def dene(w):
    keytool, java_yolu = arac('keytool'), arac('java')
    if not keytool or not java_yolu:
        atla('dalga66-hibrit', 'keytool' if not keytool else 'java')
    parola = secrets.token_urlsafe(16)
    for ad in ('a', 'b'):
        komut = [keytool, '-alias', ad, '-keystore', w/(ad+'.p12'), '-storetype', 'PKCS12',
                 '-storepass', parola]
        subprocess.run(komut+['-genkeypair', '-keyalg', 'EC', '-dname', 'CN=deney-'+ad,
                              '-validity', '1'], check=True)
        subprocess.run(komut+['-exportcert', '-file', w/(ad+'.cer')], check=True)

    def calistir(yanlis):
        java = [java_yolu, 'tools/gizli/Hibrit.java']
        es = 'b' if yanlis else 'a'
        with subprocess.Popen(java+['dinle', '0', w/'b.p12', w/(es+'.cer'), w/'b.psk'],
                              text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as b:
            b.stdin.write(parola+'\n')
            b.stdin.flush()
            satir = b.stdout.readline()
            if not satir.startswith('DINLIYOR '):
                raise RuntimeError(b.stderr.read())
            a = subprocess.run(java+['baglan', satir.split()[1], w/'a.p12', w/'b.cer', w/'a.psk'],
                               text=True, input=parola+'\n', capture_output=True, timeout=30)
            _, hata = b.communicate(timeout=30)
            if yanlis:
                assert b.returncode and a.returncode and 'SSLHandshakeException' in hata, hata
                assert not list(w.glob('*.psk'))
            else:
                assert a.returncode == b.returncode == 0, (a.stderr, hata)
                x, y = (w/'a.psk').read_bytes(), (w/'b.psk').read_bytes()
                assert len(x) == 48 and secrets.compare_digest(x, y)
                assert all(p.stat().st_mode & 0o777 == 0o600 for p in w.glob('*.psk'))
    calistir(True)
    calistir(False)
    print('JDK 25 TLS 1.3 X25519MLKEM768 iki uç, eş reddi ve 48 bayt OK')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build') as d:
        dene(Path(d))
