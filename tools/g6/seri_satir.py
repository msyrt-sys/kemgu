"""Ham seri dosyası veya SOL JSONL içindeki gelen baytları satırlara ayır."""
import base64
import json


def satirlar(yol):
    # 24 saatlik kayıt tek seferde belleğe alınmaz. Son satırın eksik
    # olabileceğini çağıran görebilsin diye satır sonunu koru.
    kalan = bytearray()
    with yol.open('rb') as f:
        jsonl = None
        for veri in f:
            if jsonl is None and veri.strip():
                jsonl = veri.lstrip().startswith(b'{')
            if jsonl:
                parca = json.loads(veri)
                if not isinstance(parca, dict) or parca.get('yon') not in ('al', 'yaz'):
                    raise ValueError('geçersiz SOL kaydı')
                if parca['yon'] != 'al':
                    continue
                kod = parca.get('baytlar')
                if not isinstance(kod, str):
                    raise ValueError('SOL baytları eksik')
                veri = base64.b64decode(kod, validate=True)
            for parca in veri.splitlines(keepends=True):
                kalan.extend(parca)
                if len(kalan) > 1 << 20:
                    raise ValueError('seri satır 1 MiB sınırını geçti')
                if kalan.endswith(b'\n'):
                    yield bytes(kalan).replace(b'\r\n', b'\n')
                    kalan.clear()
    if kalan:
        yield bytes(kalan)
