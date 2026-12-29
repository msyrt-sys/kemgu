#!/usr/bin/env python3
"""Modül çifti: aynı kaynak tek dosyada ve iki dosyaya bölünmüş olarak derlenince AYNI tanıları (kod, satır) vermelidir.

İçe aktarılan tanımın sözdizimi düğümü bu dosyada yoktur; düğüm arayıp bulamayınca susan kural modül sınırında kaybolur.
Her program kendiliğinden bölünür, satır numaraları korunur:
  A       ihlal ana dosyada, kullandığı tanımlar modülde        B       ihlal modülde, kalanı ana dosyada
  secili  `kullan lib::{ ad, ... }`                             nitelikli  `lib::ad`
Her biçim hem kaynak modülden hem arayüzden (`--arayuz`, `--arayuz-dizini`) derlenir. Tek dosyada geçerli olan program da
bölünür: orada fazla çıkan tanı yanlış rettir.

Bilinen farklar test/garanti/modul_farki.tsv içinde gerekçeleriyledir. Tabloda olmayan fark da, artık çıkmayan satır da kırmızıdır.
Kullanım: modul_cifti.py --derleyici build/codegen [--genis] [--bozma ADIM] [--sakla DIZIN] [dizin ...]
  varsayılan küme garanti programları, test/kural_korpus ve test/check_korpus; --genis test/ altındaki bütün korpuslar
"""
import argparse, collections, concurrent.futures, json, lzma, os, pathlib, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garanti

KOK = pathlib.Path(__file__).resolve().parents[2]
TABLO = KOK / 'test/garanti/modul_farki.tsv'
DAR = ['garanti', 'test/kural_korpus', 'test/check_korpus']
GENIS = DAR + ['test/gomulu_korpus', 'test/cg_korpus', 'test/ornekler', 'test/snapshots', 'test/c_mirasi', 'test/stdlib', 'tests/stdlib']

SOZ = re.compile(r'''(?P<y>//[^\n]*)|(?P<h>r(?P<d>\#+)".*?"(?P=d))|(?P<s>"[^"]*")|(?P<k>'(?:[^'\n]|\\.)*')|(?P<a>[^\W\d]\w*)|(?P<n>\d[\w.]*)|(?P<iki>::|->|=>|&&|\|\||[=!<>]=)|(?P<x>\S)''', re.S)
def sozler(s):
    r, i = [], 0
    while i < len(s):
        if s.startswith('/*', i):
            d, i = 1, i + 2
            while i < len(s) and d:
                if s.startswith('/*', i): d += 1; i += 2
                elif s.startswith('*/', i): d -= 1; i += 2
                else: i += 1
            continue
        m = SOZ.match(s, i)
        if not m: i += 1; continue
        if m.lastgroup != 'y': r.append(('ad' if m.group('a') else 'dizge' if m.group('s') or m.group('h') else 'x', m.group(), i))
        i = m.end()
    return r
class Oge: pass
BAS = {'işlev', 'yapı', 'çeşit', 'özellik', 'uygula', 'sabit', 'küresel', 'kullan', 'modül', 'genel', 'dışa', 'çıplak', 'gerçekzamanlı'}
def ogeler(s):
    """Üst düzey öğeler; tanınmayan biçimde None."""
    t = sozler(s); r = []; i = 0
    while i < len(t):
        o = Oge(); o.i0 = i; o.bas = t[i][2]; j = i; o.genel = False; o.nit = ''
        while j < len(t) and t[j][1] in ('genel', 'dışa', 'çıplak', 'gerçekzamanlı'):
            o.genel |= t[j][1] == 'genel'; j += 1
        if j >= len(t) or t[j][1] not in BAS: return None
        o.tur = t[j][1]; j += 1
        if o.tur in ('kullan', 'modül'): return None
        if o.tur == 'küresel': j += 1
        while o.tur == 'yapı' and t[j][1] in ('tekkez', 'opak') and t[j + 1][0] == 'ad': j += 1
        o.ad = t[j][1] if o.tur != 'uygula' and j < len(t) and t[j][0] == 'ad' else ''
        o.adk = t[j][2] if j < len(t) else 0
        d = 0
        while j < len(t):
            c = t[j][1]
            if c in '([{' and len(c) == 1: d += 1
            elif c in ')]}' and len(c) == 1:
                d -= 1
                if d == 0 and c == '}' and o.tur not in ('sabit', 'küresel'): break
            elif c == ';' and d == 0: break
            j += 1
        if j >= len(t): return None
        o.son = t[j][2] + 1; o.t = t[o.i0:j + 1]; o.metin = s[o.bas:o.son]; r.append(o); i = j + 1
    return r
def genellestir(o):
    """Öğeyi ve yapının alanlarını `genel` yap."""
    s = o.metin
    if o.tur in ('özellik', 'uygula', 'küresel'): return s
    if o.tur == 'yapı':
        ek = []; d = 0; bekle = False
        for k, (tur, c, p) in enumerate(o.t):
            if c == '{' and d == 0: d = 1; bekle = True; continue
            if d and bekle and tur == 'ad':
                if c != 'genel': ek.append(p - o.bas)
                bekle = False
            if d and c == ';': bekle = True
        for p in reversed(ek): s = s[:p] + 'genel ' + s[p:]
    return s if o.genel or s.startswith('dışa') else 'genel ' + s
def k0(o): return next((k for k, x in enumerate(o.t) if x[2] == o.adk), 0)
def nitele(o, adlar):
    """Modül adlarını `lib::ad` yaz (yerel ad/alan/varyant konumları dışında)."""
    s = o.metin; ek = []
    yerel = {o.t[k + 1][1] for k in range(len(o.t) - 1) if o.t[k][1] == 'için' or o.t[k][1] == 'değişken' and o.t[k - 1][1] != '&'} | {o.t[k][1] for k in range(len(o.t) - 1) if o.t[k + 1][1] == ':'}
    if o.t[k0(o) + 1:k0(o) + 2] and o.t[k0(o) + 1][1] == '<':   # kendi tip parametreleri
        i = k0(o) + 2
        while o.t[i][1] != '>': yerel.add(o.t[i][1]); i += 1
    for k, x in enumerate(o.t):   # desenin bağladığı adlar: `Q::V(a, b) =>`, `K { a } =>`
        if x[1] != '=>': continue
        j = k - 1
        while j > 0 and (o.t[j][0] in ('ad', 'dizge') or o.t[j][1] in ('::', '(', ')', ',', '{', '}') and not (o.t[j][1] == '}' and j != k - 1) and not (o.t[j][1] == '{' and o.t[j - 1][0] != 'ad')):
            if o.t[j][0] == 'ad' and o.t[j + 1][1] not in ('::', '{') and o.t[j - 1][1] != '::': yerel.add(o.t[j][1])
            j -= 1
    if yerel & adlar or any(re.fullmatch(r'd?tam\d+|kesirli\d+|metin|karakter|mantıksal', x) for x in adlar): return None   # aynı ad hem yerel hem modülün: hangisi olduğu sözcükten anlaşılmaz
    d = 0
    for k, (tur, c, p) in enumerate(o.t):
        d += (c in '([{<') - (c in ')]}>')
        if o.tur == 'çeşit' and d == 1 and o.t[k - 1][1] in ('{', ','): continue   # varyant adı
        if tur == 'ad' and c in adlar and c not in yerel and p != o.adk and (k == 0 or o.t[k - 1][1] not in ('.', '::', 'işlev')): ek.append(p - o.bas)
    for p in reversed(ek): s = s[:p] + 'lib::' + s[p:]
    return s
def dok(s, og, sec, yaz):
    """Seçili öğeleri kendi satırlarında bırakan dosya."""
    r = []; son = 0
    for o in og:
        r.append(re.sub(r'[^\n]', ' ', s[son:o.bas]))
        r.append(yaz(o) if o in sec else re.sub(r'[^\n]', ' ', o.metin)); son = o.son
    return ''.join(r).rstrip() + '\n'
def bol(s, kotu_satir):
    """(yön, ana, lib) üçlüleri. kotu_satir: tek dosyada tanı çıkan satırlar (1'den); boşsa program geçerlidir, `main` ayrılır."""
    og = ogeler(s)
    if not og: return
    satir = lambda k: s.count('\n', 0, k) + 1
    kotu = [o for o in og if any(satir(o.bas) <= k <= satir(o.son - 1) for k in kotu_satir)]
    if not kotu_satir: kotu = [o for o in og if o.ad == 'main'] or og[-1:]
    if not kotu: return
    adli = {}
    for o in og:
        if o.ad: adli.setdefault(o.ad, []).append(o)
    if any(len(v) > 1 for v in adli.values()): return
    def kullanir(o): return {adli[c][0] for tur, c, _ in o.t if tur == 'ad' and c in adli} - {o}
    uyg = [o for o in og if o.tur == 'uygula']
    # A: ihlalli öğeler ve onlara (geçişli) bağlı olanlar ana dosyada; kalanı modülde. `uygula` tipinin yanında durur.
    ana = set(kotu) | {o for o in og if o.ad == 'main' or o.tur == 'küresel'}
    while True:
        n = len(ana)
        for o in og:
            if o not in ana and kullanir(o) & ana: ana.add(o)
        # Ana dosyadaki `uygula`nın metodunu modül çağıramaz.
        metot = {o.t[k + 1][1] for o in ana if o.tur == 'uygula' for k in range(len(o.t) - 1) if o.t[k][1] == 'işlev'}
        for o in og:
            if o not in ana and any(o.t[k][1] == '.' and o.t[k + 1][1] in metot for k in range(len(o.t) - 1)): ana.add(o)
        if len(ana) == n: break
    lib = [o for o in og if o not in ana]
    def cift(yon, lib, ana):
        genel = [o.ad for o in lib if o.ad and o.tur not in ('özellik', 'küresel')]
        k = 'kullan lib;'
        if genel: k += ' kullan lib::{ ' + ', '.join(genel) + ' };'
        L = dok(s, og, lib, genellestir)
        yield yon + ' secili', k + ' ' + dok(s, og, ana, lambda o: o.metin), L
        if genel and not any(x[1] == 'satıriçi_asm' for o in ana for x in o.t):
            nit = {o: nitele(o, set(genel)) for o in ana}
            if None not in nit.values(): yield yon + ' nitelikli', 'kullan lib; ' + dok(s, og, ana, nit.get), L
    if lib: yield from cift('A', lib, ana)
    # B: ihlalli öğeler gereksinimleriyle modülde; kalanı ana dosyada.
    lib = set(kotu)
    while True:
        n = len(lib)
        for o in list(lib): lib |= kullanir(o)
        tipler = {o.ad for o in lib if o.ad}
        lib |= {o for o in uyg if any(c in tipler for _, c, _ in o.t[:12])}
        # Modülün `x.ad(..)` ile çağırdığı yöntemi tanımlayan `uygula` da gelir: hedefi yerleşik tip olabilir (`uygula<T> Dizi<T>`).
        cagri = {o.t[k + 1][1] for o in lib for k in range(len(o.t) - 1) if o.t[k][1] == '.'}
        lib |= {o for o in uyg if any(o.t[k][1] == 'işlev' and o.t[k + 1][1] in cagri for k in range(len(o.t) - 1))}
        if len(lib) == n: break
    ana = [o for o in og if o not in lib]
    if any(o.tur == 'küresel' for o in lib) and ana: return   # değişken küresel dışa açılmaz
    if any(o.ad == 'main' for o in lib):
        # main modüle geçer: başka adla dışa açılır, ana dosya onu çağırır.
        if any(adli['main'][0] in kullanir(o) for o in og): return
        mo = adli['main'][0]
        if mo.metin.count('main') != 1 or 'boş' in mo.metin.split('{')[0] or '->' not in mo.metin.split('{')[0]: return
        if re.search(r'main\s*\(\s*\)', mo.metin) is None: return
        s2 = s[:mo.adk] + 'olc_' + s[mo.adk + 4:]
        if re.search(r'\bolc_\b', s): return
        o2 = ogeler(s2)
        if not o2 or len(o2) != len(og): return
        L = dok(s2, o2, [x for x, y in zip(o2, og) if y in lib], genellestir)
        tip = re.search(r'->\s*([^{]*?)\s*$', mo.metin.split('{')[0]).group(1)
        yield 'B main', 'kullan lib; işlev main() -> ' + tip + ' { ver lib::olc_(); } ' + dok(s, og, [], None).strip() + '\n', L
    else: yield from cift('B', lib, ana)

def girdiler(kume, bozma):
    if bozma:   # tek küçük değişiklikle bozulmuş programlar (tools/derleme/bozma_taramasi.py)
        for i, x in enumerate(lzma.decompress((KOK / 'test/altin/bozma.jsonl.xz').read_bytes()).decode('utf-8').split('\n')):
            if i % bozma == 0 and x: yield 'bozma:%05d' % i, json.loads(x)['kaynak'].replace('\r\n', '\n')
    for d in kume:
        if d == 'garanti':
            for ad, s in garanti.programlar().items():
                if not ad.startswith('modul') and 'kullan lib' not in s: yield 'garanti:' + ad.replace('\t', ':'), s
            continue
        for f in sorted((KOK / d).rglob('*.kem')): yield f.relative_to(KOK).as_posix(), f.read_text(encoding='utf-8', errors='replace').replace('\r\n', '\n')

def yaz(tk): return ' '.join('%s:%s' % x for x in sorted(tk)) or '-'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--derleyici', required=True)
    ap.add_argument('--genis', action='store_true')
    ap.add_argument('--bozma', type=int, default=0, metavar='ADIM', help='donmuş 17.982 bozulmuş programın her ADIM-ıncısı da (1: hepsi)')
    ap.add_argument('--sakla', help='bölünmüş dosyaları bu (yeni) dizinde bırak')
    ap.add_argument('--is', dest='isci', type=int, default=os.cpu_count() or 4)
    ap.add_argument('kume', nargs='*')
    a = ap.parse_args()
    der = str(pathlib.Path(a.derleyici).resolve())
    kume = [x.rstrip('/') for x in a.kume] or (GENIS if a.genis else DAR)

    def dok_(f, dizin, *ek):
        r = subprocess.run([der, '--checkdump', *ek, f], capture_output=True, cwd=dizin, timeout=120)
        if r.returncode not in (0, 1): return {('COKTU', r.returncode)}
        o = r.stdout.decode('utf-8', 'replace').replace('\r\n', '\n').split('\n')
        k = {(x.split('\t')[0], int(x.split('\t')[1])) for x in o if re.match(r'[A-Z]+\d+\w?\t\d+\t', x)}
        return k if k or 'OK' in o else {('BOS', 0)}

    def ayni(t, k):
        # `Yapi = 5` T002, `m::Yapi = 5` ayrıca ya da onun yerine T022: iki biçimde de o satır reddedilir.
        cift = lambda q: {x[1] for x in q if x[0] in ('T002', 'T022')}
        return all(x[0] in ('T002', 'T022') and x[1] in cift(t) & cift(k) for x in t ^ k)

    def olc(kok, ik):
        i, (ad, s) = ik
        d = kok / ('%05d' % i); d.mkdir()
        (d / 'tek.kem').write_text(s, encoding='utf-8', newline='')
        t = dok_('tek.kem', d)
        if any(re.match(r'[PSA]\d|COKTU|BOS|T040', k[0]) for k in t): return ad, 'atlandi', []   # ayrıştırılamıyor ya da başka dosya ister
        r = []
        for yon, ana, lib in bol(s, {k[1] for k in t}):
            y = d / yon.replace(' ', '_'); (y / 'ay').mkdir(parents=True)
            (y / 'ana.kem').write_text(ana, encoding='utf-8', newline='')
            (y / 'lib.kem').write_text(lib, encoding='utf-8', newline='')
            m = dok_('lib.kem', y)
            k = dok_('ana.kem', y)
            if m and any(x[0] == 'T040' for x in k): continue   # ayrıştırılamayan modül: ana dosya denetlenmez
            r.append((yon, 'kaynak', t, k | m))
            ay = subprocess.run([der, '--arayuz', 'lib.kem'], capture_output=True, cwd=y, timeout=120)
            if ay.returncode == 0:
                (y / 'ay/lib.kemi').write_bytes(ay.stdout)
                r.append((yon, 'arayuz', t, dok_('ana.kem', y, '--arayuz-dizini', 'ay') | m))
            elif not m: r.append((yon, 'arayuz', t, {('ARAYUZ', ay.returncode)}))   # modülün kendisi reddediliyorsa arayüzü aranmaz
        return ad, 'bolundu' if r else 'bolunmez', r

    def hepsi(kok):
        with concurrent.futures.ThreadPoolExecutor(a.isci) as h: return list(h.map(lambda ik: olc(kok, ik), enumerate(girdiler(kume, a.bozma))))
    if a.sakla:
        kok = pathlib.Path(a.sakla); kok.mkdir(parents=True); son = hepsi(kok)
    else:
        with tempfile.TemporaryDirectory() as td: son = hepsi(pathlib.Path(td))

    bek = {}
    for s in TABLO.read_text(encoding='utf-8').split('\n'):
        if s and not s.startswith('#'):
            x = s.split('\t'); bek[tuple(x[:3])] = tuple(x[3:5])
            if len(x) < 6 or not x[5].strip(): print('HATA tabloda gerekce yok:', s); return 1
    n = kotu = bilinen = 0; goruldu = set(); durum = collections.Counter(x[1] for x in son); gecerli = 0
    for no, (ad, _, r) in enumerate(son):
        for yon, yol, t, k in r:
            n += 1; gecerli += not t
            if ayni(t, k): continue
            an, o = (ad, yon, yol), (yaz(t - k), yaz(k - t))
            goruldu.add(an)
            if bek.get(an) == o: bilinen += 1; continue
            kotu += 1; print('HATA [%05d] %s [%s, %s]: eksik %s, fazla %s%s' % (no, *an, *o, ', tabloda: eksik %s, fazla %s' % bek[an] if an in bek else ''))
    adlar = {x[0] for x in son}
    for an in bek:
        if an not in goruldu and (an[0] in adlar or any(an[0].startswith(d + ':') or an[0].startswith(d + '/') for d in kume)):
            kotu += 1; print('HATA tabloda ama artik fark yok (satiri sil): %s [%s, %s]' % an)
    if durum['bolundu'] < 100 and not a.kume: kotu += 1; print('HATA yalniz %d program bolunebildi' % durum['bolundu'])
    print('MODUL CIFTI %s: %d program (%s), %d olcum (%d gecerli program), %d bilinen fark, %d hata' % (
        'HATA' if kotu else 'OK', len(son), ', '.join('%s %d' % x for x in sorted(durum.items())), n, gecerli, bilinen, kotu))
    return 1 if kotu else 0

if __name__ == '__main__':
    sys.exit(main())
