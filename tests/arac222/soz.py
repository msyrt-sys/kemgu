"""Derleyici tablosu, --token, TextMate ve gerçek sağlayıcının parçaları."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ["tools/editor", "tools/belge"]
from dil_uret import anahtarlar
from sozcuk_uret import olc
from tm_belirtec import Belirtec


def denetle(soz, gramer, parcalar):
    tm = Belirtec(gramer)
    for ad in soz:
        boy = len(ad)
        renk = list(tm.tara(ad))
        if len(renk) != 1 or renk[0][:2] != (0, boy) or renk[0][2] == "variable.other.kemgu":
            raise ValueError(f"renk {ad}")
        if list(tm.tara(ad + "ç")) != [(0, boy+1, "variable.other.kemgu")]:
            raise ValueError(f"sınır {ad}")
    if len(parcalar) != len(soz) or {ad for ad, _ in parcalar} != set(soz):
        raise ValueError("parça listesi")
    for ad, govde in parcalar:
        if not govde.startswith(ad) or "$" not in govde or dict(olc([govde])).get(ad) != soz[ad]:
            raise ValueError(f"gövde {ad}")


def ana():
    soz = dict(anahtarlar())
    if len(soz) != 46 or dict(olc(soz)) != soz:
        raise ValueError("anahtar_tip ve --token tutarsız")
    gramer = json.loads(Path("editor/vscode-kemgu/syntaxes/kemgu.tmLanguage.json").read_bytes())
    parcalar = json.loads(subprocess.check_output(["node", "-e", """
        const {tamamlamalar} = require('./editor/vscode-kemgu/istemci');
        const v = {CompletionItem: class {constructor(label) {this.label = label;}},
                   CompletionItemKind: {Snippet: 14}, SnippetString: class {constructor(s) {this.value = s;}}};
        const sonuc = tamamlamalar(v, {items: [{label: 'işlev', kind: 14}]});
        console.log(JSON.stringify(sonuc.map(o => [o.label, o.insertText.value])));
    """]))
    denetle(soz, gramer, parcalar)
    for ad, eski, yeni in (("renk eğer", "eğer", "eger"), ("sınır değilse", "(?!", "(?:|")):
        # Bir kuralı boz. Bildirim yakalamalarının kalıbını sabit bırak.
        k = next(x for x in gramer["patterns"] if x.get("name") == "keyword.control.kemgu")
        once = k["match"]
        k["match"] = once.replace(eski, yeni)
        try:
            denetle(soz, gramer, parcalar)
        except ValueError as e:
            if str(e) != ad:
                raise
        else:
            raise ValueError("Sessiz bozma " + ad)
        k["match"] = once
    for hata, bozuk in [("parça listesi", parcalar[:-1]), ("gövde boş", [["boş", "boş"], *parcalar[1:]])]:
        try:
            denetle(soz, gramer, bozuk)
        except ValueError as e:
            if str(e) != hata:
                raise
        else:
            raise ValueError("Sessiz bozma " + hata)
    print(len(soz), "sözcük, renk ve parça eşleşti. Dört bozma yakalandı.")


if __name__ == "__main__":
    if not shutil.which("node"):
        print("ATLANDI (node yok): arac222 soz")
        raise SystemExit(0)
    ana()
