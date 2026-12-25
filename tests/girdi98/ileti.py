"""C — Kısa çerçevelerde EOF, sıra ve iptal. Her örnek ayrı süreçte."""
from io import BytesIO
import subprocess

from ortak import KEM
from oturum import dogrula, oku, paket


def yanitlar(veri):
    p = subprocess.run([KEM, "--lsp"], input=veri, capture_output=True, timeout=10)
    dogrula(p.returncode, 0)
    akim = BytesIO(p.stdout)
    sonuc = {}
    while akim.tell() < len(p.stdout):
        m = oku(akim)
        dogrula(m["jsonrpc"], "2.0")
        if m["id"] in sonuc:
            raise ValueError(m)
        sonuc[m["id"]] = m
    return sonuc, p.stderr


def dene(k):
    bas = paket("initialize", dict(capabilities={}), 1) + paket("initialized")
    son = paket("shutdown", no=9)
    cik = paket("exit")
    ara = paket("workspace/symbol", dict(query=""), 2)
    iptal = paket("$/cancelRequest", dict(id=2))
    # İstek tamamlandıktan sonraki iptal cevabı geri alamaz.
    r, hata = yanitlar(bas + ara + iptal + son + cik)
    dogrula((sorted(r), r[2]["result"], r[9]["result"], hata), ([1, 2, 9], [], None, b""))
    for veri in (b"Content-Leng", b"Content-Length: 0\r\n\r\n", b"X: 1\r\n\r\n{"):
        dogrula(yanitlar(bas + veri), ({1: r[1]}, b""))
    for veri, devam in ((b"Content-Length: 8\r\n\r\n{", b""),
                        (b"Content-Length: 1\r\n\r\n{", ara + son + cik)):
        y, hata = yanitlar(bas + veri + devam)
        dogrula(hata.startswith(b"LSP: json parse hatasi:"), True)
        dogrula(y, r if devam else {1: r[1]})
    # Başarılı denetim ile protokol hatasını birbirinden ayır.
    for ad, veri, kod, eski in (
        ("erken", ara + bas + son + cik, -32002, {"result": []}),
        ("bilinmeyen", bas + paket("kemgu/bilinmeyen", no=2) + son + cik, -32601, {}),
        ("kapanis", bas + son + ara + cik, -32600, {}),
    ):
        y, hata = yanitlar(veri)
        dogrula(hata, b"")
        cevap = y.pop(2, {})
        dogrula(y, {1: r[1], 9: r[9]})
        if cevap.get("error", {}).get("code") == kod:
            k.dene(ad, None)
        else:
            dogrula(cevap, dict(jsonrpc="2.0", id=2, **eski) if eski else {})
            k.dene(ad, "sonuç" if cevap else "yanıtsız")
    print("C · 9 protokol dizisi")
