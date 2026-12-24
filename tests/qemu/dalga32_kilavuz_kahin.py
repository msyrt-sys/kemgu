"""Canlı kılavuz dizinini ve tam metin aramasını Markdown kaynağıyla karşılaştır."""

import argparse
from pathlib import Path
import re
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/codex'))
from dalga32_kilavuz_indeks import denetle, konular


def kilavuz_kos(c):
    kayitlar=konular()

    def liste(eslesen):
        return ''.join(f'{ad} {baslik}\n' for ad,baslik,_ in eslesen).encode()

    c.run('kilavuz konular',liste(kayitlar))
    beklenen=[k for k in kayitlar if 'pencere' in (k[1]+'\n'+k[2]).lower()]
    assert beklenen and any('pencere' not in k[1].lower() for k in beklenen)
    c.run('kilavuz ara pencere',liste(beklenen))
    c.run('kilavuz ara PENCERE',liste(beklenen))
    # Beklenen konuları üreticinin kök tablosunu çağırmadan Markdown'dan seç.
    def kok_konular(bicimler):
        kelimeler=re.compile(r'(?<![a-zçğıöşü])(?:'+bicimler+r')(?![a-zçğıöşü])')
        return [k for k in kayitlar if kelimeler.search((k[1]+' '+k[2]).replace('İ','i').replace('I','ı').lower())]

    pencere=kok_konular('pencere|pencerede|pencereler|pencerelerden|pencerelerin|'
                        'pencerenin|penceresi|penceresini|penceresinin|penceresinde|pencereye')
    assert len(pencere)>=4
    c.run('kilavuz ara --kok pencerelerden',liste(pencere))
    c.run('kilavuz ara --kok pencere',liste(pencere))
    c.run('kilavuz ara --kok PENCERELERİN',liste(pencere))
    islemci=kok_konular('işlemci|işlemciye|işlemcilerin')
    assert islemci
    c.run('kilavuz ara --kok İşlemcİye',liste(islemci))
    c.run('kilavuz ara --kok IşlemcIye',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz ara --kok pence',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz ara --kok',b'HATA kilavuz ara --kok <sozcuk>\n')
    c.run('kilavuz ara --kok iki kelime',b'HATA kilavuz ara --kok <sozcuk>\n')
    _,baslik,govde=next(k for k in kayitlar if k[0]=='yerel-ag-ve-http')
    c.run('kilavuz konu yerel-ag-ve-http',f'{baslik}\n{govde}\n'.encode())
    for ad in ('notlar', 'qemu-paylasilan-klasoru', 'pencereli-masaustu',
               'seri-konsol', 'agdan-acilis', 'terminal', 'donanim-raporu'):
        _, baslik, govde = next(k for k in kayitlar if k[0] == ad)
        c.run(f'kilavuz konu {ad}', f'{baslik}\n{govde}\n'.encode())
    masa_kilavuzu(c)
    # Son konudaki sözcüğü de bul. İki kayıt arasındaki sıfır baytı
    # atlayıp başlığın sonuyla gövdenin başını birleştirme.
    assert 'yardim' in kayitlar[-1][2]
    beklenen=[k for k in kayitlar if 'yardim' in (k[1]+'\n'+k[2]).replace('I','ı').lower()]
    c.run('kilavuz ara yardim',liste(beklenen))
    sinir=kayitlar[0][1][-4:]+kayitlar[0][2][:4]
    assert sinir.isascii() and sinir.isalpha()
    assert not any(sinir.lower() in (b+'\n'+g).lower() for _,b,g in kayitlar)
    c.run('kilavuz ara '+sinir,b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz ara xkqzxqz',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz konu xkqzxqz',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz ara',b'HATA kilavuz konular, ara <metin>, konu <ad>\n')
    print(f'KILAVUZ OK {len(kayitlar)} konu, gövdeden arama ve doğrudan konu atlama',flush=True)


def masa_kilavuzu(c, ornek=None):
    kayitlar = {ad: (baslik, govde) for ad, baslik, govde in konular()}
    baslik, govde = kayitlar['masaustu']
    assert baslik=='Masaüstü'
    for tus in ('Alt+F1', 'Alt+Tab', 'Ctrl+S', 'Ctrl+C', 'Ctrl+V', 'F2', 'F3', 'Super+F1', 'Super+V'):
        assert tus in govde, tus
    c.run('kilavuz konu masaustu', f'{baslik}\n{govde}\n'.encode())
    if ornek:
        # Masaüstü konusu ekranı aşınca kabuk görünür satırları yukarı kaydırır.
        c.screen()
    for ad in ('arm64-ramfb-masaustu', 'masaustunde-oturum-ve-cop-kutusu',
               'masaustunde-uygulama-alistirmalari'):
        baslik, govde = kayitlar[ad]
        c.run(f'kilavuz konu {ad}', f'{baslik}\n{govde}\n'.encode())
    if ornek:
        c.run('temizle')
    baslik, govde = kayitlar['masaustunde-ilk-ayarlar']
    c.run('kilavuz konu masaustunde-ilk-ayarlar', f'{baslik}\n{govde}\n'.encode())
    if ornek:
        from dalga42_masaustu_kahin import uygulama_hucre

        uygulama_hucre(c,8,8,baslik,on=0xffffff,arka=0x102040,satirlar=4)
        satir, _ = uygulama_hucre(c,8,8,govde.splitlines()[-1],on=0xffffff,arka=0x102040,satirlar=(800 - 8) // 16 - 1)
        _, yol = uygulama_hucre(c,8,satir+16,'KABUK_HAZIR',on=0xffffff,arka=0x102040)
        ornek.write_bytes(yol.read_bytes())
    c.run('kilavuz konu masaustu-gecersiz', b'HATA kilavuz eslesmesi bulunamadi\n')


def kos(w, ornek=None):
    from surec_kahin import SurecConsole

    usb,nvme,sata=imajlar(w,{})
    with boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)
        if ornek:
            masa_kilavuzu(c, ornek)
        else:
            denetle()
            kilavuz_kos(c)
        c.shutdown()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma',type=Path)
    p.add_argument('--ornek',type=Path)
    a=p.parse_args()
    kos(a.calisma.resolve(),a.ornek)
