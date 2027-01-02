"""Konak sınamalarının koruduğu kuralları tek tek bozar. Her bozmada kendi sınaması kırmızı olmalı."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

KOK = Path(__file__).resolve().parents[3]
IK, BE, DU = 'test/ornekler/kem_os_kabuk_ikame.kem', 'test/ornekler/kem_os_betik.kem', 'drivers/uygulama/durum.kem'
KONSOL, SECIM, TAMPON = 'drivers/ekran/konsol.kem', 'drivers/girdi/secim.kem', 'drivers/duzenle/tampon.kem'
BOZ = {'tests/drivers/uygulama/kabuk_sozcuk_test.kem': [
    ('M1 kaçış çifti', IK, 'eğer c==92 { eğer i<n { ver i+1; } ver i; }', ''),
    ('M1 çift tırnakta kaçış', IK, 'eğer c==92 { i=i+2; }\n            değilse eğer kb_ikame_mi', 'eğer kb_ikame_mi'),
    ('M2 ikame sonunda tırnak', IK, 'i=kb_parca_derin(s,i,derin);\n            eğer i<0 { ver i; }', 'i=i+1;'),
    ('M3 burada belge', BE, '        i=kb_parca_son(s,i);\n        eğer i== -1 { ver hata("ikame kapanis parantezi eksik"); }\n        // Kapanmayan', '        i=i+1;\n        // Kapanmayan'),
    ('M5 sözcük çözme', BE, 'dizi_yaz(xs,i,kb_coz(kb_pisir(dizi_al(xs,i))));', ''),
    ('M5 tırnaklı boşluk', BE, '            i=kb_parca_son(s,i);\n            eğer i== -2', '            i=i+1;\n            eğer i== -2'),
    ('M6 tek tırnak', BE, 'eğer c==92 veya (c==39 ve değil cift) {', 'eğer c==92 {'),
    ('M6 kaçış', BE, 'eğer c==92 veya (c==39 ve değil cift) {', 'eğer c==39 ve değil cift {'),
    ('değerin tırnağı', BE, 'deger=kb_deger(deger,cift);', ''),
    ('M12 tırnaklı bayt', IK, 'eğer kb_ozel(c) { dizi_ekle(b,255 olarak tam8); c=c|128; }', ''),
    ('boş tırnak', IK, 'eğer i==son { dizi_ekle(b,255 olarak tam8); dizi_ekle(b,128 olarak tam8); }', ''),
    ('durum deseni', DU, 'değişken duz: mantıksal=k==255;', 'değişken duz: mantıksal=yanlış;'),
], 'tests/drivers/ekran/konsol_kucult_test.kem': [
    ('M4 en yeni satırlar', KONSOL, 'iken k.y>=yuk { konsol_kaydir_bolge(k,0,k.satirlar-1); k.y=k.y-1; }', ''),
    ('M4 sığan imleç', KONSOL, 'iken k.y>=yuk { konsol_kaydir_bolge', 'iken k.y>0 { konsol_kaydir_bolge'),
], 'tests/drivers/girdi/birlesik_harf_test.kem': [
    ('M10 sözcük', SECIM, 'veya secim_isaret_mi(k)', ''),
    ('M10 satır adımı', SECIM, 'iken i<n ve secim_isaret_mi(dizi_al(xs,i)) { i=i+1; }', ''),
    ('M10 satır geri', SECIM, 'iken i>1 ve secim_isaret_mi(dizi_al(xs,i-1)) { i=i-1; }', ''),
    ('M10 belge adımı', TAMPON, 'iken du_isaret_mi(t,j) { j=du_ileri(t,j); }', ''),
    ('M10 belge geri', TAMPON, 'iken j>0 ve du_isaret_mi(t,j) ve du_bayt(t,j-1)!=10 { j=du_geri(t,j); }', ''),
]}


def kos(w, derleyici, rt, test):
    with open(w/'t.ll', 'wb') as f:
        if subprocess.run([derleyici, '--llvm', test], cwd=w, stdout=f).returncode:
            raise AssertionError('derlenmedi')
    subprocess.run(['clang', '-w', '-O1', '-x', 'ir', w/'t.ll', '-x', 'none', rt, '-lm', '-lpthread', '-o', w/'t'], check=True)
    try:
        r = subprocess.run([w/'t'], capture_output=True, encoding='utf-8', errors='replace', timeout=20)
    except subprocess.TimeoutExpired:
        return 1, 'beklenen [sonlanma]'  # Bölünen tırnak dizi atamasını döngüye sokar.
    return r.returncode, r.stdout


if __name__ == '__main__':
    derleyici, rt = (str(Path(a).resolve()) for a in sys.argv[1:3])
    with TemporaryDirectory() as td:
        w = Path(td)
        for ad in (*subprocess.check_output(['git', 'ls-files', 'drivers', 'stdlib'], cwd=KOK, text=True).splitlines(), IK, BE, *BOZ):
            if ad.endswith('.kem'):
                (w/ad).parent.mkdir(parents=True, exist_ok=True)
                (w/ad).write_bytes((KOK/ad).read_bytes())
        for test, bozmalar in BOZ.items():
            kod, cikti = kos(w, derleyici, rt, test)
            assert kod == 0 and ' OK' in cikti, (test, cikti)
            for ad, yol, eski, yeni in bozmalar:
                s = (KOK/yol).read_text(encoding='utf-8')
                assert s.count(eski) == 1, (ad, s.count(eski))
                (w/yol).write_text(s.replace(eski, yeni), encoding='utf-8')
                kod, cikti = kos(w, derleyici, rt, test)
                (w/yol).write_text(s, encoding='utf-8')
                assert kod and 'beklenen [' in cikti, (ad, kod, cikti)
                print('KIRMIZI', ad, cikti.count('beklenen ['), flush=True)
