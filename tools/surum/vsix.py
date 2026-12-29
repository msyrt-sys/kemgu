"""Yerel eklentiyi sabit sıralı ve zaman damgalı bir VSIX olarak paketle."""
import argparse
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

UZANTI = Path(__file__).resolve().parents[2] / "editor/vscode-kemgu"
DOSYALAR = ("package.json", "extension.js", "istemci.js", "README.md",
            "language-configuration.json", "syntaxes/kemgu.tmLanguage.json")


def xml(kok):
    return ET.tostring(kok, encoding="utf-8", xml_declaration=True)


def bildirim(paket):
    kok = ET.Element("PackageManifest", Version="2.0.0",
                     xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011")
    bilgi = ET.SubElement(kok, "Metadata")
    ET.SubElement(bilgi, "Identity", Language="tr-TR", Id=paket["name"],
                  Version=paket["version"], Publisher=paket["publisher"])
    ET.SubElement(bilgi, "DisplayName").text = paket["displayName"]
    ET.SubElement(bilgi, "Description").text = paket["description"]
    ET.SubElement(bilgi, "Categories").text = ",".join(paket["categories"])
    ozellikler = ET.SubElement(bilgi, "Properties")
    ET.SubElement(ozellikler, "Property", Id="Microsoft.VisualStudio.Code.Engine",
                  Value=paket["engines"]["vscode"])
    ET.SubElement(ET.SubElement(kok, "Installation"), "InstallationTarget", Id="Microsoft.VisualStudio.Code")
    ET.SubElement(kok, "Dependencies")
    varliklar = ET.SubElement(kok, "Assets")
    for tur, ad in [("Code.Manifest", "package.json"), ("Services.Content.Details", "README.md")]:
        ET.SubElement(varliklar, "Asset", Type="Microsoft.VisualStudio." + tur,
                      Path="extension/" + ad, Addressable="true")
    return xml(kok)


def vsix():
    dosyalar = {}
    for ad in DOSYALAR:
        yol = UZANTI / ad
        if yol.resolve() != yol or not yol.is_file():
            raise ValueError(f"Eksik veya bağlı uzantı girdisi: {ad}")
        dosyalar["extension/" + ad] = yol.read_bytes()
    dosyalar["extension.vsixmanifest"] = bildirim(json.loads(dosyalar["extension/package.json"]))
    turler = ET.Element("Types", xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    for ek, tur in [("js", "application/javascript"), ("json", "application/json"),
                    ("md", "text/markdown"), ("vsixmanifest", "text/xml")]:
        ET.SubElement(turler, "Default", Extension=ek, ContentType=tur)
    dosyalar["[Content_Types].xml"] = xml(turler)

    # Sıkıştırmasız kayıt, farklı zlib sürümlerinde de aynı baytları üretir.
    cikti = io.BytesIO()
    with ZipFile(cikti, "w") as z:
        for ad, veri in sorted(dosyalar.items()):
            bilgi = ZipInfo(ad, (1980, 1, 1, 0, 0, 0))
            bilgi.create_system = 3
            bilgi.external_attr = 0o100644 << 16
            z.writestr(bilgi, veri)
    return cikti.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("hedef", type=Path)
    p.parse_args().hedef.write_bytes(vsix())
