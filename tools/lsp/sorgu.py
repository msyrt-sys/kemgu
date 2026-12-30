"""Açık belgelerde üst düzey adlar, işlev parametreleri ve yerel kapsamlar."""
from bisect import bisect_right
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from belge import AD, TURLER

KOK = Path(__file__).resolve().parent
SOZLUK = KOK / "kemgu_sozcukler.json"
if not SOZLUK.exists():
    SOZLUK = KOK.parent / "editor" / SOZLUK.name
DIL = json.loads(SOZLUK.read_bytes())
SABIT = {a: dict(label=a, kind=14) for a in (*DIL["anahtar"], *DIL["tipler"])}


def parcalar(b, bas=0, son=None, aranan=None):
    once = ""
    for n in range(bas, len(b.dizin) if son is None else son):
        satir = b.dizin[n]
        if aranan and satir[3] and once in (";", "{", "}") and aranan not in b.satir[n]:
            once = ";"
            yield once, (n, satir[0][-1][1])
            continue
        for a, k in satir[0]:
            once = a
            yield a, (n, k)


def bolum(b, yer, aranan=None):
    # Aynı satırdaki birden çok bildirim de ayrı kapsamlardır.
    j = bisect_right(b.baslar, yer[0])
    bas = b.baslar[max(j-2, 0)] if j else 0
    son = b.baslar[j] + 1 if j < len(b.baslar) else None
    ilk, bitis = (bas, 0), None
    for i in b.baslar[max(0, j-2):j+1]:
        for _, k, _ in b.dizin[i][1]:
            if (i, k) <= yer:
                ilk = (i, k)
            else:
                bitis = (i, k)
                break
        if bitis:
            break
    return [(a, p) for a, p in parcalar(b, ilk[0], son, aranan) if p >= ilk and (not bitis or p < bitis)]


def parametreler(liste):
    # İşlev adı, varsa tür parametreleri, sonra değer parametreleri.
    der = 0
    for i, (a, _) in enumerate(liste):
        if a == "(" and der == 0:
            break
        if a in ("{", ";", "="):
            return
        der += (a == "<") - (a == ">")
    else:
        return
    bas = i+1
    for j in range(bas, len(liste)):
        a = liste[j][0]
        if not der and a in (",", ")"):
            if j > bas:
                yield liste[bas:j]
            if a == ")":
                return
            bas = j+1
        elif a in ("(", "[", "<"):
            der += 1
        elif a in (")", "]", ">"):
            der = max(0, der-1)


def yazi(b, liste):
    _, (i, a) = liste[0]
    ad, (j, z) = liste[-1]
    if i == j:
        return b.satir[i][a:z+len(ad)]
    return " ".join([b.satir[i][a:], *b.satir[i+1:j], b.satir[j][:z+len(ad)]])


def kapsamlar(liste, son, aranan=None):
    # Parametre işlev adını, yerel bağ da kendi ilk değerini örtmez.
    parametre = {p for param in parametreler(liste)
                 for i, (_, p) in enumerate(param[:-1]) if param[i+1][0] == ":"}
    kapsam = [{}]
    bekleyen = {}
    once = ""
    bildirim = None
    for i, (a, p) in enumerate(liste):
        if p > son:
            break
        bildirim = None
        if a == "{":
            kapsam.append({})
        elif a == "}" and len(kapsam) > 1:
            bekleyen.pop(len(kapsam), None)
            kapsam.pop()
            if len(kapsam) == 1:
                kapsam[0].clear()
        elif a == ";" and len(kapsam) in bekleyen:
            ad, yer = bekleyen.pop(len(kapsam))
            kapsam[-1][ad] = yer
        elif p in parametre:
            kapsam[0][a] = p
        elif len(kapsam) > 1 and once in ("değişken", "sabit", "için") and AD.fullmatch(a):
            if once == "için":
                kapsam[-1][a] = p
            else:
                bildirim = (a, p)
                bekleyen[len(kapsam)] = bildirim
        if a == aranan:
            gorunen = {ad: yer for kat in kapsam for ad, yer in kat.items()}
            if bildirim:
                gorunen[a] = p
            yield i, gorunen
        once = a
    if aranan is None:
        gorunen = {ad: yer for kat in kapsam for ad, yer in kat.items()}
        if bildirim:
            gorunen[bildirim[0]] = bildirim[1]
        yield None, gorunen


def yereller(liste, son):
    return next(kapsamlar(liste, son))[1]


def cagri(liste, yer):
    yigin = []
    for i, (a, p) in enumerate(liste):
        if p >= yer:
            break
        if a in ("(", "[", "{"):
            yigin.append([i, 0])
        elif yigin and a in (")", "]", "}"):
            yigin.pop()
        elif yigin and a == ",":
            yigin[-1][1] += 1
    for i, sira in reversed(yigin):
        if i and liste[i][0] == "(" and AD.fullmatch(liste[i-1][0]):
            return i-1, sira
    return None


def ust(b):
    if b.adlar is None:
        b.adlar = {a: (p, tur) for a, p, tur in b.ustler()}
    return b.adlar


def modul(belgeler, uri, ad):
    if not ad or ust(belgeler[uri]).get(ad, (None, None))[1] != "kullan":
        return None
    yol = urlsplit(uri)
    for u in belgeler:
        diger = urlsplit(u)
        if ((diger.scheme, diger.netloc) == (yol.scheme, yol.netloc)
                and Path(unquote(diger.path)) == Path(unquote(yol.path)).with_name(ad + ".kem")):
            return u
    return None


def disari(b, p):
    for i in range(p[0], -1, -1):
        for a, k in reversed(b.dizin[i][0]):
            if (i, k) >= p:
                continue
            if a in (";", "{", "}"):
                return False
            if a in ("genel", "dışa"):
                return True
    return False


def coz(belgeler, uri, liste, i, kapsam=None):
    a, p = liste[i]
    b = belgeler[uri]
    if i and liste[i-1][0] == ".":
        return None
    if i >= 2 and liste[i-1][0] == "::":
        uri = modul(belgeler, uri, liste[i-2][0])
        if uri is None:
            return None
        b = belgeler[uri]
        t = ust(b).get(a)
        if not t or not disari(b, t[0]):
            return None
    else:
        yerel = (yereller(liste, p) if kapsam is None else kapsam).get(a)
        # Alan bildirimi ve yapı kurucusundaki etiket bir değer başvurusu değil.
        if i+1 < len(liste) and liste[i+1][0] == ":" and yerel != p:
            if ust(b).get(a, (None,))[0] != p:
                return None
        if yerel:
            return uri, yerel, "yerel"
        t = ust(b).get(a)
    return (uri, *t) if t and t[1] != "kullan" else None


def tamamla(belgeler, uri, liste, yer):
    on = [a for a, p in liste if p < yer]
    if on and AD.fullmatch(on[-1]):
        on.pop()
    aday = {}
    nitelikli = len(on) >= 2 and on[-1] == "::"
    if nitelikli:
        uri = modul(belgeler, uri, on[-2])
    else:
        aday.update(SABIT)
    if uri:
        b = belgeler[uri]
        for a, p, tur in b.ustler():
            if not nitelikli or disari(b, p):
                aday[a] = dict(label=a, kind=TURLER[tur], detail=tur)
    if not nitelikli:
        for a in yereller(liste, yer):
            aday[a] = dict(label=a, kind=6, detail="yerel")
    return dict(isIncomplete=False, items=list(aday.values()))


def imza(belgeler, uri, liste, yer):
    c = cagri(liste, yer)
    if not c:
        return None
    i, sira = c
    hedef = coz(belgeler, uri, liste, i)
    if not hedef or hedef[2] != "işlev":
        return None
    u, p, _ = hedef
    b = belgeler[u]
    baslik = []
    for a, k in parcalar(b, p[0]):
        if k < p:
            continue
        if a in ("{", ";"):
            break
        baslik.append((a, k))
    params = [dict(label=yazi(b, x)) for x in parametreler(baslik)]
    if not baslik:
        return None
    return dict(signatures=[dict(label=yazi(b, baslik), parameters=params)],
                activeSignature=0, activeParameter=max(0, min(sira, len(params)-1)))


def aday_bolumler(b, ad):
    # Bir gövdeyi, adı kaç kez içerirse içersin yalnız bir kez çöz.
    son = (-1, -1)
    for n, s in enumerate(b.satir):
        if n < son[0] or ad not in s:
            continue
        for a, k in b.dizin[n][0]:
            if a == ad and (n, k) > son:
                liste = bolum(b, (n, k), ad)
                son = liste[-1][1]
                yield liste


def basvurular(belgeler, ad, hedef, yeni=None):
    for uri, b in belgeler.items():
        if hedef[2] == "yerel":
            if uri != hedef[0]:
                continue
            bolumler = [bolum(b, hedef[1])]
        else:
            bolumler = aday_bolumler(b, ad)
        for liste in bolumler:
            if yeni and hedef[2] == "yerel" and any(a == yeni for a, _ in liste):
                raise ValueError("Yeni ad gövdede kullanılıyor")
            for i, kat in kapsamlar(liste, liste[-1][1], ad):
                if coz(belgeler, uri, liste, i, kat) == hedef:
                    if yeni in kat:
                        raise ValueError("Yeni ad yerel bir adı gölgeler")
                    yield uri, liste[i][1]


def sorgu(belgeler, uri, tur, params):
    b = belgeler[uri]
    yer = b.yer(params["position"])
    liste = bolum(b, yer)
    if tur == "completion":
        return tamamla(belgeler, uri, liste, yer)
    if tur == "signatureHelp":
        return imza(belgeler, uri, liste, yer)
    for i, (ad, p) in enumerate(liste):
        if p[0] == yer[0] and p[1] <= yer[1] <= p[1]+len(ad) and AD.fullmatch(ad):
            hedef = coz(belgeler, uri, liste, i)
            break
    else:
        hedef = None
    if not hedef:
        if tur == "rename":
            raise ValueError("İmleçte yeniden adlandırılabilir bir ad yok")
        return None
    u, konum, _ = hedef
    if tur == "definition":
        return dict(uri=u, range=belgeler[u].aralik(konum, ad))
    if tur == "references":
        yerler = basvurular(belgeler, ad, hedef)
        dahil = params.get("context", {}).get("includeDeclaration", True)
        return [dict(uri=v, range=belgeler[v].aralik(k, ad)) for v, k in yerler
                if dahil or (v, k) != (u, konum)]
    yeni = params["newName"]
    if not AD.fullmatch(yeni) or yeni in SABIT or yeni in ust(belgeler[u]):
        raise ValueError("Geçersiz veya kullanılmış ad")
    degisim = {}
    for v, k in basvurular(belgeler, ad, hedef, yeni):
        degisim.setdefault(v, []).append(dict(range=belgeler[v].aralik(k, ad), newText=yeni))
    return dict(changes=degisim)
