"""Canlı kılavuz dizinini ve tam metin aramasını Markdown kaynağıyla karşılaştır."""

from pathlib import Path
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools/codex'))
from dalga32_kilavuz_indeks import denetle, konular


def kilavuz_kos(c):
    denetle()
    kayitlar=konular()

    def liste(eslesen):
        return ''.join(f'{ad} {baslik}\n' for ad,baslik,_ in eslesen).encode()

    c.run('kilavuz konular',liste(kayitlar))
    beklenen=[k for k in kayitlar if 'pencere' in (k[1]+'\n'+k[2]).lower()]
    assert beklenen and any('pencere' not in k[1].lower() for k in beklenen)
    c.run('kilavuz ara pencere',liste(beklenen))
    c.run('kilavuz ara PENCERE',liste(beklenen))
    _,baslik,govde=next(k for k in kayitlar if k[0]=='yerel-ag-ve-http')
    c.run('kilavuz konu yerel-ag-ve-http',f'{baslik}\n{govde}\n'.encode())
    c.run('kilavuz ara xkqzxqz',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz konu xkqzxqz',b'HATA kilavuz eslesmesi bulunamadi\n')
    c.run('kilavuz ara',b'HATA kilavuz konular, ara <metin>, konu <ad>\n')
    print(f'KILAVUZ OK {len(kayitlar)} konu, gövdeden arama ve doğrudan konu atlama',flush=True)


def kos(w):
    from surec_kahin import SurecConsole

    usb,nvme,sata=imajlar(w,{})
    with boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)
        kilavuz_kos(c)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
