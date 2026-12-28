"""Derleyici dışında kalan make çağrılarını, çokluklarıyla birlikte kaydet."""
import ast
import re
from collections import Counter
from pathlib import Path

from make_tarifleri import tarifleri_ayir, veritabani_oku

KOK = Path(__file__).resolve().parents[2]
TABLO = KOK / 'docs/drivers/codex83_tekrar.tsv'
BETIK = re.compile(r'\b(?:tests?|otomasyon)/[\w./-]+\.(?:sh|py)\b')
# İkinci derleyici döngüsünün geri gelmesi sayımı sessizce değiştirmesin.
CIFT = re.compile(r"""for \w+ in [^;\n]*kemgu[^;\n]*codegen|calisma_iki_tur\b|\w+_DERLEYICILER\b""")
IKIZ = re.compile(r'(?<=_bolum)_(?:c|self)\b|(?<=_bolum)_(?:c|self)(?=_)|'
                  r'(?<=_verim)_(?:c|self)(?=_)|(?<=_saglamlik)_(?:c|self)(?=_)|'
                  r'(?<=_rtc)_(?:c|self)(?=_)|(?<=_irq)_(?:c|self)$|(?<=_karma)_(?:c|self)$|'
                  r'(?<=41-uzun)-(?:c|self)$|(?<=41-bosta)-(?:c|self)$')
ORTAM = re.compile(r'UEFI_DERLEYICI=build/codegen ')
# Windows'ta boştur (setarch yok); çağrı kalıbı aynı kalır.
ASAN_KOS = re.compile(r'ASAN_RUN="[^"]*"')
DONGU = re.compile(r'for (\w+) in ([^;]+); do ')


def ac(satir):
    """Bir make komutundaki iç içe kip/mimari döngülerini ayrı çağrılara aç."""
    m = DONGU.search(satir)
    if m:
        for deger in m[2].split():
            kalan = satir[:m.start()] + satir[m.end():]
            kalan = kalan.replace('$$'+'{'+m[1]+'}', deger)
            yield from ac(kalan.replace('$$'+m[1], deger))
        return
    for es in BETIK.finditer(satir):
        yol = es[0]
        if yol == 'otomasyon/chatgpt/dogrula.sh':
            continue
        on, son = satir[:es.start()], satir[es.end():]
        ortam = ' '.join(x for x in on.split() if '=' in x and x[0].isupper())
        arg = re.split(r'\s*(?:[;|]|&&)', son)[0]
        arg = re.sub(r'\bbuild/codegen\b', '', arg)
        yield yol, ' '.join((ortam + ' ' + arg.replace('"', '')).split()) or 'varsayılan'


def boyutlar(ad, yol, arg):
    # Bu üç çiftte eski ikili adı, başka bir girdiyi de seçiyordu.
    if ad not in ('calistir_x86_bolum_kesinti', '_dalga41-guc-kes', 'calistir_arm_kabul_prova'):
        yield arg
        return
    agac = ast.parse((KOK / yol).read_text(encoding='utf-8'))
    for dongu in ast.walk(agac):
        if not isinstance(dongu, ast.For):
            continue
        if ad == 'calistir_arm_kabul_prova':
            if isinstance(dongu.target, ast.Tuple) and ast.unparse(dongu.target) == '(ad, imaj)':
                for cift in dongu.iter.elts:
                    yield arg + ' imaj=' + ast.literal_eval(cift.elts[0])
        elif isinstance(dongu.target, ast.Name) and dongu.target.id == 'tohum':
            for tohum in ast.literal_eval(dongu.iter):
                yield f'{arg} tohum={tohum}'


def oku(makefile):
    veri = veritabani_oku(KOK, makefile, 'tests/drivers/Makefile.drivers')
    tarifler = tarifleri_ayir(veri)
    yerel = re.findall(r'^([\w-]+): (\w+) := (.*)$', veri, re.M)
    bilinen = {(ad, yol): yer for ad, yol, yer, _, _ in satirlar()}
    for yol in sorted({y for _, y in bilinen}):
        metin = (KOK / yol).read_text(encoding='utf-8')
        if CIFT.search(metin):
            raise ValueError(f'{yol}: yinelenen derleyici turu')
    # Tarihsel kayıt işi isteyen hedefindir. Ortak önkoşullara taşınan
    # tarifleri de izle. Make aynı çağrıda elmasın tabanını bir kez çalıştırır.
    tuketenler = {}
    for hedef in {ad for ad, _ in bilinen}:
        bekleyen = [hedef]
        while bekleyen:
            ad = bekleyen.pop()
            if ad not in tarifler or hedef in tuketenler.get(ad, ()):
                continue
            tuketenler.setdefault(ad, set()).add(hedef)
            bekleyen.extend(tarifler[ad].onkosullar)
    sonuc = Counter()
    for ad, tarif in tarifler.items():
        if not tarif.komut:
            continue
        komut = tarif.komut.replace('\\\n', ' ').replace('.exe', '')
        for k, degisken, deger in yerel:
            if k == ad:
                komut = komut.replace('$('+degisken+')', deger)
        for satir in komut.splitlines():
            satir = ' '.join(satir.strip().lstrip('@').split())
            if IKIZ.search(ad) or CIFT.search(satir):
                raise ValueError(f'{ad}: ikiz hedef veya derleyici döngüsü')
            satir = satir.replace('$(subst _dalga42-,,$@)', ad.removeprefix('_dalga42-'))
            satir = satir.replace('$(if $(filter calistir_x86_masaustu_dayanim_uzun,$@),uzun,kisa)', ad.split('_')[-1])
            for yol, arg in ac(ASAN_KOS.sub('ASAN_RUN="setarch -R"', ORTAM.sub('', satir))):
                for hedef in tuketenler.get(ad, ()):
                    yer = bilinen.get((hedef, yol))
                    if yer:
                        for girdi in boyutlar(hedef, yol, arg):
                            sonuc[hedef, yol, yer, girdi] += 1
    return sonuc


def satirlar():
    for satir in TABLO.read_text(encoding='utf-8').splitlines()[1:]:
        yield satir.split('\t')


def envanter(makefile):
    print('hedef\tbetik\tderleyici boyutu\töteki boyutlar (make girdisi)\tçağrı')
    for satir, n in sorted(oku(makefile).items()):
        print(*satir, n, sep='\t')


def denetle(makefile):
    # Tohum ve imaj yolları ayrı girdilerdi. Yalnız özdeş çiftleri böl.
    once = Counter()
    for ad, yol, yer, arg, sayi in satirlar():
        bolen = 1 if yer.endswith(' + ayrı girdi') else 2
        if int(sayi) % bolen:
            raise ValueError(f'{ad}: derleyici çifti eksik')
        once[ad, yol, yer, arg] += int(sayi) // bolen
    sonra = oku(makefile)
    for ad, fark in (('Eksik', once - sonra), ('Fazla', sonra - once)):
        for kayit, n in sorted(fark.items()):
            print(f'{ad} ({n}): {kayit}')
    print(f'{len(sonra)} çağrı kalıbı, {sum(sonra.values())} giriş')
    return once == sonra
