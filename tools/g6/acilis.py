"""WS-Man üzerinden bir sonraki açılışın SOL ayarını seç."""
import xml.etree.ElementTree as xml
from urllib.request import (build_opener, Request, HTTPDigestAuthHandler,
                            HTTPPasswordMgrWithDefaultRealm, ProxyHandler)
from uuid import uuid4
from m900 import SOAP, ADDR, WSMAN, CIM, dugum

AYAR = 'http://intel.com/wbem/wscim/1/amt-schema/1/AMT_BootSettingData'
HIZMET = CIM + 'CIM_BootService'
AKTAR = 'http://schemas.xmlsoap.org/ws/2004/09/transfer/'
ROL = 'SetBootConfigRole'


def hazirla(adres, parola, bios):
    depo = HTTPPasswordMgrWithDefaultRealm()
    depo.add_password(None, adres, 'admin', parola)
    istemci = build_opener(ProxyHandler({}), HTTPDigestAuthHandler(depo))

    def iste(kaynak, eylem, girdi=None):
        zarf = xml.Element(f'{{{SOAP}}}Envelope')
        ust = dugum(zarf, SOAP, 'Header')
        dugum(ust, ADDR, 'To', adres)
        dugum(ust, ADDR, 'Action', eylem)
        dugum(ust, ADDR, 'MessageID', f'urn:uuid:{uuid4()}')
        dugum(dugum(ust, ADDR, 'ReplyTo'), ADDR, 'Address', ADDR+'/role/anonymous')
        dugum(ust, WSMAN, 'ResourceURI', kaynak)
        govde = dugum(zarf, SOAP, 'Body')
        if girdi is not None:
            govde.append(girdi)
        istek = Request(adres, data=xml.tostring(zarf, encoding='utf-8'),
                        headers={'Content-Type': 'application/soap+xml; charset=utf-8'})
        with istemci.open(istek, timeout=10) as cevap:
            veri = cevap.read(65537)
        if len(veri) > 65536:
            raise ValueError('Uzun WS-Man yanıtı')
        b = xml.fromstring(veri).find(f'{{{SOAP}}}Body')
        if b is None or b.find(f'{{{SOAP}}}Fault') is not None:
            raise ValueError('WS-Man hatası')
        return b

    # Aygıtın bildirdiği diğer alanları koru.
    ayar = iste(AYAR, AKTAR+'Get').find(f'{{{AYAR}}}AMT_BootSettingData')
    if ayar is None:
        raise ValueError('Açılış ayarı yok')
    for ad, sec in [('UseSOL', True), ('BIOSSetup', bios)]:
        alan = ayar.find(f'{{{AYAR}}}{ad}')
        if alan is None:
            raise ValueError('Eksik açılış ayarı')
        alan.text = 'true' if sec else 'false'
    iste(AYAR, AKTAR+'Put', ayar)
    rol = xml.Element(f'{{{HIZMET}}}{ROL}_INPUT')
    hedef = dugum(rol, HIZMET, 'BootConfigSetting')
    dugum(hedef, ADDR, 'Address', ADDR+'/role/anonymous')
    ref = dugum(hedef, ADDR, 'ReferenceParameters')
    dugum(ref, WSMAN, 'ResourceURI', CIM+'CIM_BootConfigSetting')
    dugum(dugum(ref, WSMAN, 'SelectorSet'), WSMAN, 'Selector',
          'Intel(r) AMT: Boot Configuration 0').set('Name', 'InstanceID')
    dugum(rol, HIZMET, 'Role', '1')
    b = iste(HIZMET, HIZMET+'/'+ROL, rol)
    if b.findtext(f'{{{HIZMET}}}{ROL}_OUTPUT/{{{HIZMET}}}ReturnValue') != '0':
        raise ValueError('Açılış rolü seçilemedi')
