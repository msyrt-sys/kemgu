"""Derleyici dışında kalan make çağrılarını, çokluklarıyla birlikte kaydet."""
import re
from collections import Counter
from pathlib import Path

from make_tarifleri import tarifleri_ayir, veritabani_oku

KOK = Path(__file__).resolve().parents[2]
TABLO = KOK / 'docs/drivers/codex83_tekrar.tsv'
BETIK = re.compile(r'\b(?:tests?|otomasyon)/[\w./-]+\.(?:sh|py)\b')
CIFT = re.compile(r"""['"](?:build/)?(kemgu|codegen)['"],\s*['"](?:build/)?(codegen|kemgu)['"]|kemgu\S* (?:build/)?codegen""")
IKIZ = re.compile(r'(?<=_bolum)_(?:c|self)\b|(?<=_bolum)_(?:c|self)(?=_)|'
                  r'(?<=_verim)_(?:c|self)(?=_)|(?<=_saglamlik)_(?:c|self)(?=_)|'
                  r'(?<=_rtc)_(?:c|self)(?=_)|(?<=_irq)_(?:c|self)$|(?<=_karma)_(?:c|self)$|'
                  r'(?<=41-uzun)-(?:c|self)$|(?<=41-bosta)-(?:c|self)$')
ORTAM = re.compile(r'(?:SUREC_DERLEYICILER|NIC_DERLEYICILER|UEFI_DERLEYICI)=\S+ ')
DONGU = re.compile(r'for (\w+) in ([^;]+); do ')


def hedef(ad):
    return IKIZ.sub('', ad).replace('apic_bolum', 'apic')


def ac(satir):
    """Bir make komutundaki iç içe kip/mimari döngülerini ayrı çağrılara aç."""
    m = DONGU.search(satir)
    if m:
        for deger in m[2].split():
            if deger != 'kemgu':
                yield from ac((satir[:m.start()] + satir[m.end():]).replace('$$'+m[1], deger))
        return
    for es in BETIK.finditer(satir):
        yol = es[0]
        if yol == 'otomasyon/chatgpt/dogrula.sh':
            continue
        on, son = satir[:es.start()], satir[es.end():]
        ortam = ' '.join(x for x in on.split() if '=' in x and x[0].isupper() and not x.startswith('KEMGU=build/kemgu'))
        arg = re.split(r'\s*(?:[;|]|&&)', son)[0]
        arg = re.sub(r'\bbuild/(?:kemgu|codegen)(?:\.exe)?\b', '', arg).replace('-self.jsonl', '.jsonl').replace('-c.jsonl', '.jsonl').replace('--iki-derleyici', '')
        yield yol, ' '.join((ortam + ' ' + arg.replace('"', '')).split()) or 'varsayılan'


def cift_mi(yol):
    p = KOK / yol
    if not p.is_file():
        return False
    s = p.read_text(encoding='utf-8')
    return (CIFT.search(s) or ('$KEMGU' in s and '$CODEGEN' in s and 'check_kapisi' not in yol)
            or yol.endswith('kabul78_arm.py'))


def oku(makefile, eski=False):
    veri = veritabani_oku(KOK, makefile, 'tests/drivers/Makefile.drivers')
    tarifler = tarifleri_ayir(veri)
    yerel = re.findall(r'^([\w-]+): (\w+) := (.*)$', veri, re.M)
    bilinen = {} if eski else {(ad, yol): yer for ad, yol, yer, _, _ in satirlar()}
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
            if 'SUREC_DERLEYICILER=' in satir and not IKIZ.search(ad):
                continue
            if ad in ('calistir_arm_smp_surec', 'calistir_arm_fat32', 'test-dalga64', 'yuk-taramasi'):
                continue
            satir = satir.replace('$(subst _dalga42-,,$@)', ad.removeprefix('_dalga42-'))
            satir = satir.replace('$(if $(filter calistir_x86_masaustu_dayanim_uzun,$@),uzun,kisa)', ad.split('_')[-1])
            for yol, arg in ac(ORTAM.sub('', satir)):
                if eski:
                    if IKIZ.search(ad):
                        yer = 'ikiz hedef'
                    elif 'kemgu codegen' in satir or 'dalga52_duzenle.py' in satir:
                        yer = 'make döngüsü'
                    elif cift_mi(yol):
                        yer = 'ortam' if 'DERLEYICILER' in (KOK/yol).read_text(encoding='utf-8') else 'betik döngüsü'
                    else:
                        continue
                else:
                    yer = bilinen.get((ad, yol))
                    if not yer:
                        continue
                sonuc[hedef(ad), yol, yer, arg] += (
                    2 if eski and yer != 'ikiz hedef' and not ('dalga52_duzenle.py' in satir and 'kemgu codegen' not in satir) else 1)
    return sonuc


def satirlar():
    for satir in TABLO.read_text(encoding='utf-8').splitlines()[1:]:
        yield satir.split('\t')


def envanter(makefile):
    print('hedef\tbetik\tderleyici boyutu\töteki boyutlar (make girdisi)\tçağrı')
    for satir, n in sorted(oku(makefile, True).items()):
        print(*satir, n, sep='\t')
