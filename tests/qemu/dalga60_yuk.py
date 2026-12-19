"""T2 kapılarını Dalga 58'in iki TCG konuğuyla yük altında ölç."""
from dalga58_yuk import KAPILAR, tara


def kopru(*adlar):
    return [(rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t2_{ad}_test[.]kem$', 1)
            for ad in adlar]


OKUYUCU = {
    'dalga60-kutu': kopru('agac', 'kutu'),
    'dalga60-yerlesim': kopru('blok', 'satir', 'sinir', 'kaydir', 'boya', 'tablo', 'alt'),
    'dalga60-ag': kopru('url', 'icerik'),
    'dalga60-envanter': [('T2 sınır tablosu OK [0-9]+$', 1),
                         (r'(kemgu|codegen) T1 [0-9]+ kaynak sıfır tavan OK$', 2)],
    'dalga60-ekran': [(f'build/{d} T2 QMP zemin, yazı reftest ve kaydırma OK$', 1)
                      for d in ('kemgu', 'codegen')],
    'dalga60-getir': [('T2 HTTP 9/9 OK$', 2), ('T2 TLS 4/4 OK$', 2)],
    'dalga60-masa': kopru('okuma') + [('T2 Okuyucu OK$', 2)],
    'dalga43-tarayici': [('DALGA48 HTTP OK .*', 2)],
}

if __name__ == '__main__':
    KAPILAR.update(OKUYUCU)
    raise SystemExit(tara([*OKUYUCU, 'dalga59-html', 'dalga59-css', 'dalga59-ek']))
