"""Kurulum paketinin gerçek sunucusunu ve VSIX içindeki istemciyi çalıştır."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path[:0] = ["tests/lsp275", "tests/lsp255"]
from tani import ornekler
from paket import kur
from cift import AD
from olcum import olcum
from yarim import dene


BOZMALAR = [
    ("if (oner &&", "if (false &&", "yazım önerisi"),
    ("son = b;", "son = a + 1;", "düzeltme sonu"),
    ("son = a;", "son = b;", "düzeltme sonu"),
    ("metin = 'değişken ';", "metin = '';", "düzeltme metni"),
    ("kayit?.d !== d || kayit.surum !== d.version", "kayit?.d !== d", "eski sürüm"),
    ("t.source === 'kemgu'", "true", "yabancı tanı"),
    ("sag[1].split(/[^\\p{L}_0-9]+/u).includes(ad)", "false", "uygunsuz düzeltme"),
]

TANI = [
    ("aralik(t.range), t.message,", "aralik({...t.range, end: t.range.start}), t.message,", "tanı sonu"),
    ("new v.Range(i, k, i, k)", "new v.Range(i, k, i, k+1)", "bildirim sonu"),
    ("bildirimEkle(v, d, tani);", "", "bildirim sayısı"),
    ("satir.toString('utf8', 0, bayt).length", "bayt", "bildirim sütunu"),
    ("aralik(t.range), t.message,", "aralik(t.range), t.message.split('  Yardım:')[0],", "ileti ve yardım"),
    ("aralik(t.range), t.message,", "new v.Range(0,0,0,0), t.message,", "birinci konum"),
]


GEZIN = [
    ("golgeOlabilir && !x.modul", "false && !x.modul", "başvuru kümesi"),
    ("if (tur === 'definition') return hedef;", "if (tur === 'definition') return null;", "seçmeli tanım"),
    ("sonuc.push({uri: x.uri, range: x.range});", "void 0;", "başvuru kümesi"),
    ("liste.push({range: x.range, newText: ek.newName});", "void 0;", "adlandırma kümesi"),
    ("gezinti && baslangic !== donem", "false", "başka belge değişti"),
    ("adlarMetni.includes(ek.newName)", "false", "çakışan ad"),
]


ISTEK = [
    ("bag.yan.simgeler ??=", "bag.yan.simgeler =", "istek sayısı tanım"),
    ("if (!bag || bag.golgeOlabilir)", "if (true)", "istek sayısı tanım"),
    ("if (golgeOlabilir && !x.modul", "if (!x.modul", "istek sayısı başvuru"),
]


def boz(komut, istemci, grup):
    kaynak = istemci.read_bytes().decode()
    yol = istemci.with_name("bozuk.js")
    for eski, yeni, hedef in grup:
        if kaynak.count(eski) != 1:
            raise ValueError(f"Bozma noktası tek değil {eski}")
        yol.write_bytes(kaynak.replace(eski, yeni).encode())
        kip = "tanı" if grup is TANI else "onarım"
        r = subprocess.run([yol if a == istemci else a for a in komut] + [kip],
                           capture_output=True, timeout=12, encoding="utf-8")
        if r.returncode != 1 or "AssertionError" not in r.stderr or hedef not in r.stderr:
            raise ValueError((hedef, r.returncode, r.stderr))
        print("Kırmızı", hedef, flush=True)


def ana():
    with TemporaryDirectory(dir="build", prefix="lsp275-") as td:
        kok = Path(td).resolve()
        giris = kur(kok)
        dene([giris, "--lsp"])
        olcum([giris, "--lsp"], 1)
        istemci = kok / "istemci.js"
        ornek = kok / "veri.json"
        ornek.write_bytes(json.dumps(ornekler(kok), ensure_ascii=False).encode())
        duz = kok / "onarim.json"
        liste = [(s.replace("^", ""), eski, yeni) for s, eski, yeni, _ in AD.values()]
        liste += [
            ('işlev f(){ değişken hesap = 7; yazdir("😀"); yazdir_tam(hespa); }', "hespa", "hesap"),
            ('işlev f(){ yazdir("😀"); sayı = 4; yazdir_tam(sayı); }', "", "değişken "),
            ("işlev f(){\n  sayı = 42;\n}", "", "değişken "),
            ("işlev topla(){} işlev toplu(){} işlev f(){ tople(); }", None, None),
            ("işlev f(){ toplam = toplam+1; }", None, None),
            ("işlev f(){ sayı == 4; }", None, None),
            ("işlev f(){ sayı += 4; }", None, None),
            ("işlev f(){ yazdir_tam(sayı); }", None, None),
        ]
        duz.write_bytes(json.dumps(liste, ensure_ascii=False).encode())
        komut = ["node", "tests/lsp275/editor.js", istemci, giris, ornek, duz]
        subprocess.run(komut, check=True, timeout=20)
        gezin = ["node", "tests/lsp275/gezin.js", istemci, giris, kok]
        subprocess.run(gezin, check=True, timeout=10)
        ek = ["node", "tests/lsp275/ek.js", istemci, giris, "40", "denetle"]
        subprocess.run(ek, check=True, timeout=10)
        boz(ek, istemci, ISTEK)
        boz(gezin, istemci, GEZIN)
        boz(komut, istemci, BOZMALAR)
        boz(komut, istemci, TANI)


if __name__ == "__main__":
    if not shutil.which("node"):
        print("ATLANDI (node yok): lsp275 istemci")
        raise SystemExit(0)
    ana()
