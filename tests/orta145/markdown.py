from ortak import basla
import re


def kac(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def sar(ad, t):
    return f"<{ad}>{t}</{ad}>"


def satir(s, n=0):
    cikti = []
    while s:
        bag = re.match(r"\[(.*?)\]\(([^)]*)\)", s)
        if bag and re.fullmatch(r"(?:https?://.+|#.+|/(?!/).*)", bag[2]) and not re.search(
                r"[\x00-\x20\\\x7f]", bag[2]):
            cikti.append(f'<a href="{kac(bag[2])}">{kac(bag[1])}</a>')
            s = s[bag.end():]
            continue
        if re.match(r"\\[!-~]", s):
            cikti.append(kac(s[1]))
            s = s[2:]
            continue
        ac = re.match(r"\*\*|\*|~~|`", s)
        if ac and (j := s.find(ac[0], ac.end())) > ac.end():
            etiket = {"**": "strong", "*": "em", "~~": "del", "`": "code"}[ac[0]]
            t = s[ac.end():j]
            cikti.append(sar(etiket, kac(t) if n >= 8 or etiket == "code" else satir(t, n+1)))
            s = s[j+ac.end():]
        else:
            cikti.append(kac(s[0]))
            s = s[1:]
    return "".join(cikti)


def tur(s):
    for ifade, ad in [(r"^$", ""), ("```", "pre"), ("#{1,6} ", "h"), (r"(---|\*\*\*)$", "hr"),
                      ("> ", "blockquote"), ("[-*] ", "ul"), (r"[0-9]+\. ", "ol")]:
        if re.match(ifade, s):
            return ad
    return "p"


def sutun(s):
    return s[1:-1].split("|") if len(s) >= 3 and s[0] == s[-1] == "|" else []


def isle(s):
    ham = [x.removesuffix("\r") for x in s.removesuffix("\n").split("\n")]
    g = [x.strip(" \t\r\n") for x in ham]
    d = []

    def tablo(i):
        if i+1 >= len(g):
            return False
        a, b = map(sutun, g[i:i+2])
        return len(a) == len(b) > 0 and all(re.fullmatch("-{3,}", t.strip()) for t in b)

    def sat(y, et):
        return sar("tr", "".join(sar(et, satir(t.strip())) for t in sutun(y)))

    i = 0
    while i < len(g):
        t = g[i]
        ad = tur(t)
        if ad == "pre":
            dil = t[3:].strip()
            ek = f' class="language-{dil}"' if re.fullmatch("[a-zA-Z0-9-]+", dil) else ""
            if "```" not in g[i+1:]:
                raise ValueError("çit")
            j = g.index("```", i+1)
            d += [f"<pre><code{ek}>", *map(kac, ham[i+1:j]), "</code></pre>"]
            i = j+1
        elif ad in ("", "hr", "h"):
            if ad == "hr":
                d.append("<hr>")
            if ad == "h":
                a, _, b = t.partition(" ")
                d.append(sar("h"+str(len(a)), satir(b)))
            i += 1
        elif tablo(i):
            d.extend(["<table>", sat(t, "th")])
            i += 2
            while i < len(g) and len(sutun(g[i])) == len(sutun(t)):
                d.append(sat(g[i], "td"))
                i += 1
            d.append("</table>")
        else:
            ic = []
            while i < len(g) and tur(g[i]) == ad and not tablo(i):
                x = g[i]
                if ad in ("ul", "ol"):
                    x = x.split(" ", 1)[1]
                    x = re.sub(r"^\[x\] ", "☑ ", re.sub(r"^\[ \] ", "☐ ", x))
                    ic.append(sar("li", satir(x)))
                else:
                    ic.append(satir(x[2:] if ad == "blockquote" else x))
                i += 1
            d.append(sar(ad, ("" if ad in ("ul", "ol") else " ").join(ic)))
    return "\n".join(d)


yuk = "## Başlık\n> **alıntı** & *çay*\n- [x] iş\n- [ ] başka\n\n"*60
vakalar = [
    ("# Gün & ay", "<h1>Gün &amp; ay</h1>"),
    ("```kem\n  <ok>\n```", '<pre><code class="language-kem">\n  &lt;ok&gt;\n</code></pre>'),
    ("```", "HATA çit"), ("**a *b* c**", "<p><strong>a <em>b</em> c</strong></p>"),
    ("a\nb\n\n---", "<p>a b</p>\n<hr>"), ("[a](javascript:x)", "<p>[a](javascript:x)</p>"),
    ('[a](https://a/?x&y)', '<p><a href="https://a/?x&amp;y">a</a></p>'),
    ("1. A\r\n2. B", "<ol><li>A</li><li>B</li></ol>"),
    ("|a|b|\n|---|---|\n|ç|1|", "<table>\n<tr><th>a</th><th>b</th></tr>\n<tr><td>ç</td><td>1</td></tr>\n</table>"),
    (r"\* ~~sil~~ `*`", "<p>* <del>sil</del> <code>*</code></p>"),
    ("", ""), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py markdown
if __name__ == "__main__":
    basla(isle)
