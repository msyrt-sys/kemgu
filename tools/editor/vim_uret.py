"""Aynı envanterden Vim renk gruplarını üret."""
from gramer_uret import SOZ, siniflar
from sozcuk_uret import DIZIN

VIM = DIZIN / "vim/syntax/kemgu.vim"


def vim():
    gruplar = {}
    for ad, sinif in siniflar(SOZ).items():
        grup = {"constant": "Constant", "storage": "Type", "variable": "Identifier",
                "support": "Function"}.get(sinif.split(".")[0], "Keyword")
        if sinif.startswith("keyword.operator"):
            grup = "Operator"
        if sinif in ("storage.type.declaration", "storage.modifier"):
            grup = "Keyword"
        gruplar.setdefault(grup, []).append(ad)

    satirlar = ['" vim_uret.py ile üretilir.', 'if exists("b:current_syntax")',
                "  finish", "endif", "syntax case match"]
    for grup, adlar in sorted(gruplar.items()):
        satirlar.append("syntax keyword kemgu" + grup + " " + " ".join(sorted(adlar)))
    satirlar.extend([
        r'syntax match kemguNumber /\<\%(0[xX][0-9a-fA-F_]*\|0[bB][01_]*\|0[oO][0-7_]*\|[0-9][0-9_]*\%(\.\.\@![0-9_]*\)\?\%([eE][+-]\?[0-9_]*\)\?\)/',
        r'syntax region kemguString start=/"/ skip=/\\./ end=/"/ oneline',
        r'syntax region kemguString start=/\<r\z(#*\)"/ end=/"\z1/',
        r"syntax match kemguCharacter /'\%([^'\\]'\|\\''\@!\)/",
        r'syntax match kemguComment +//.*$+',
        r'syntax region kemguBlock start=+/\*+ end=+\*/+ contains=kemguBlock',
        'highlight default link kemguBlock Comment',
    ])
    for grup in [*sorted(gruplar), "Number", "String", "Character", "Comment"]:
        satirlar.append(f"highlight default link kemgu{grup} {grup}")
    return "\n".join(satirlar) + '\nlet b:current_syntax = "kemgu"\n'


if __name__ == "__main__":
    VIM.parent.mkdir(parents=True, exist_ok=True)
    VIM.write_text(vim(), encoding="utf-8")
