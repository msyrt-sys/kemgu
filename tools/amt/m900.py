#!/usr/bin/env python3
"""Intel AMT WS-Man güç komutları ve SOL için amtterm başlatıcısı."""

import argparse
from getpass import getpass
from http.client import HTTPException
from pathlib import PurePosixPath
import subprocess
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPDigestAuthHandler, HTTPPasswordMgrWithDefaultRealm, ProxyHandler, Request, build_opener
from uuid import uuid4
import xml.etree.ElementTree as xml


SOAP = 'http://www.w3.org/2003/05/soap-envelope'
ADDR = 'http://schemas.xmlsoap.org/ws/2004/08/addressing'
WSMAN = 'http://schemas.dmtf.org/wbem/wsman/1/wsman.xsd'
CIM = 'http://schemas.dmtf.org/wbem/wscim/1/cim-schema/2/'
POWER = CIM + 'CIM_PowerManagementService'
STATE = {'ac': '2', 'kapat': '8', 'yeniden-baslat': '10'}
METHOD = 'RequestPowerStateChange'


def dugum(kok, uzay, ad, deger=None):
    sonuc = xml.SubElement(kok, f'{{{uzay}}}{ad}')
    sonuc.text = deger
    return sonuc


def istek(adres, komut):
    zarf = xml.Element(f'{{{SOAP}}}Envelope')
    baslik = dugum(zarf, SOAP, 'Header')
    dugum(baslik, ADDR, 'To', adres)
    dugum(baslik, ADDR, 'Action', f'{POWER}/{METHOD}')
    dugum(baslik, ADDR, 'MessageID', f'urn:uuid:{uuid4()}')
    dugum(dugum(baslik, ADDR, 'ReplyTo'), ADDR, 'Address', ADDR + '/role/anonymous')
    dugum(baslik, WSMAN, 'ResourceURI', POWER)
    dugum(baslik, WSMAN, 'OperationTimeout', 'PT8S')
    govde = dugum(dugum(zarf, SOAP, 'Body'), POWER, f'{METHOD}_INPUT')
    dugum(govde, POWER, 'PowerState', STATE[komut])
    sistem = dugum(govde, POWER, 'ManagedElement')
    dugum(sistem, ADDR, 'Address', ADDR + '/role/anonymous')
    konum = dugum(sistem, ADDR, 'ReferenceParameters')
    dugum(konum, WSMAN, 'ResourceURI', CIM + 'CIM_ComputerSystem')
    seciciler = dugum(konum, WSMAN, 'SelectorSet')
    dugum(seciciler, WSMAN, 'Selector', 'CIM_ComputerSystem').set('Name', 'CreationClassName')
    dugum(seciciler, WSMAN, 'Selector', 'ManagedSystem').set('Name', 'Name')
    return xml.tostring(zarf, encoding='utf-8', xml_declaration=True)


def guc(adres, kullanici, parola, komut):
    uri = urlsplit(adres)
    if (uri.scheme not in ('http', 'https') or not uri.hostname or uri.username or uri.password or
            PurePosixPath(uri.path) != PurePosixPath('/wsman') or uri.query or uri.fragment):
        raise ValueError('Adres http[s]://sunucu:port/wsman biçiminde olmalı')
    parolalar = HTTPPasswordMgrWithDefaultRealm()
    parolalar.add_password(None, adres, kullanici, parola)
    istemci = build_opener(ProxyHandler({}), HTTPDigestAuthHandler(parolalar))
    rq = Request(adres, data=istek(adres, komut), headers={'Content-Type': 'application/soap+xml; charset=utf-8'})
    with istemci.open(rq, timeout=10) as yanit:
        veri = yanit.read(65537)
    if len(veri) > 65536:
        raise ValueError('WS-Man yanıtı 64 KiB sınırını aştı')
    zarf = xml.fromstring(veri)
    kod = zarf.findtext(f'{{{SOAP}}}Body/{{{POWER}}}{METHOD}_OUTPUT/{{{POWER}}}ReturnValue')
    if kod != '0':
        raise ValueError(f'AMT güç isteği başarısız (dönüş {kod or "yok"})')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('komut', choices=(*STATE, 'sol'))
    p.add_argument('hedef', help='Güç komutları için WS-Man adresi, SOL için makine adı veya IP')
    p.add_argument('--kullanici', default='admin')
    a = p.parse_args()
    try:
        if a.komut == 'sol':
            if not a.hedef or a.hedef.startswith('-'):
                raise ValueError('SOL için geçerli makine adı veya IP gerekli')
            return subprocess.run(['amtterm', '-u', a.kullanici, '--', a.hedef], check=False).returncode
        guc(a.hedef, a.kullanici, getpass('AMT parolası: '), a.komut)
    except (OSError, HTTPException, URLError, ValueError, xml.ParseError) as hata:
        p.exit(1, f'AMT: {hata}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
