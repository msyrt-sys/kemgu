"""1920×1080 GOP için canlı ve kayıtlı H6 turunun ortak adımları."""
import re

GOP = b'GOP 1920 1080 7680 1'
HAZIR = b'MASAUSTU HAZIR 1920x1080'
ILK = 'Terminal 1'
DOSYA = 'Dosyalar'
RESIM = 'Görüntüleyici'
IZLE = 'Görev yöneticisi'
# QMP RGB kesitleri: tests/qemu/masa_ozet.py ozetler(). Başlıklar ayrıca
# bağımsız PSF çizimiyle eşleştirilir. Görev yöneticisinin CPU ve bellek
# yüzdeleri her karede değişir. QEMU'da o anki QMP görüntüsüyle karşılaştır.
DUVAR = '38fd50c1c09a24723e164c1ae1f0eb7c2722848e61cfaaa0ef6f43067632927b'
CUBUK = '8097ea17dcbc1eccfbe6af3ea8637c78e545408012ed4904a2ee2a5e5547b15e'
UYGULAMA = {
    ILK: (
        '26e5d4b17fd8375af07c29a380a8f32950b68df1c7b81803d4832753011bc782',
        'e7998055e8a26c7d77815242af09fb94902132c32ba40da870fa35760861af67'),
    'Terminal 2': (
        '0fd7a26a837e3c5c4fc5709a164236da44da2d4cd24b27c36ff6f8df7d24cabe',
        'e7998055e8a26c7d77815242af09fb94902132c32ba40da870fa35760861af67'),
    DOSYA: (
        '6083c99332f8b89cfe919788a5a7fb83cbbdf3fbabd096e3c77c15403780f3fc',
        'fda31bf353ee88d1ff4f69c915c4e9197383e297f3456b0cbc46d368330ba087'),
    RESIM: (
        'a6d63631b42b01e00987f97e55448ac855879bae96624ae9ba04dbe338f7cdd9',
        '6d65ddc010df7c10a086b6d48c85b9720f96df553b5e06f04125cf8303fa6fff'),
    'Düzenle': (
        '796ddd1dc6d68dd5ec767865f3cfb41ebac78a9695d8e24a6266c34af2ce0287',
        '492d9c3bc82c7f11ae2efcbb5c811877eff67d51acd8b7bfe7fcefb93b2034ad'),
    'Ayarlar': (
        'aca84deb47ade00971e41471aace6980d7caffe55b741e28ee1c274b72db149f',
        'cc401765a177fd1e2a18b1324ab7c59407d6a1aeda6c5089ee5afabb79241bf9'),
    IZLE: (
        '1f6e53f906e6431d3399728efcf39a875f52275feb9fa9a1517c48f8aa4f7627',
        None),
}


def tasima(x, y):
    return [f'fare {x+32} {y+10} 0', f'fare {x+32} {y+10} 1',
            f'fare {x+136} {y+58} 1', f'fare {x+136} {y+58} 0', 'fare 0 0 0']


def adimlar():
    yield 'ilk', ILK, 64, 64, []
    # Menü son seçimi hatırlar. Ok sayıları önceki seçime göredir.
    kapat = ['tus 62 0 2 4']
    for ad, asagi in [('Terminal 2', 0), (DOSYA, 1), ('Düzenle', 1), ('Ayarlar', 2), (IZLE, 2)]:
        ac = ['tus 59 0 2 4'] + ['tus 336 0 2 0'] * asagi + ['tus 28 0 2 0']
        yield ad+' aç', ad, 80, 72, ac
        if ad == DOSYA:
            sec = ['fare 180 140 0', 'fare 180 140 1', 'fare 180 140 0',
                   'fare 0 0 0', 'tus 28 0 2 0']
            yield RESIM+' aç', RESIM, 96, 80, sec
            yield RESIM+' taşı', RESIM, 200, 128, tasima(96, 80)
            yield RESIM+' kapat', DOSYA, 80, 72, kapat
        yield ad+' taşı', ad, 184, 120, tasima(80, 72)
        yield ad+' kapat', ILK, 64, 64, kapat


def denetle(adim, gelen):
    ad, uygulama, x, y, _ = adim
    baslik, icerik = UYGULAMA[uygulama]
    beklenen = [f'duvar 1824 16 80 48 {DUVAR}', f'cubuk 0 1056 80 24 {CUBUK}',
                f'baslik {x} {y} 160 24 {baslik}', f'icerik {x} {y+24} 160 32 {icerik or "[0-9a-f]{64}"}']
    if len(gelen) != len(beklenen):
        raise ValueError(f'{ad}: dört bölge bekleniyor')
    for alan, satir in zip(beklenen, gelen):
        if not re.fullmatch(b'EKRAN OZET '+alan.encode(), satir):
            raise ValueError(f'{ad}: {satir!r} beklenen {alan}')


def kayit(satirlar):
    satirlar = list(satirlar)
    if any(not s.endswith(b'\n') for s in satirlar):
        raise ValueError('Yarım seri kaydı')
    veri = [s.rstrip(b'\r\n') for s in satirlar]
    # Her olayın kabulü ve işlenmesi ilgili kareden önce gelmeli.
    # Seri yankı, istem ve ilgisiz açılış satırları ölçüme katılmaz.
    # Elle açılan masaüstünden önce otomatik açılışın kapalı olması normal.
    isaretler = (b'MASAUSTU ', b'MASA ', b'EKRAN OZET', b'RAMDISK RED', b'HATA ')
    akim = iter(s for s in veri if (s.startswith(isaretler) or re.match(rb'GOP [0-9]', s))
                 and s != b'MASAUSTU ATLANDI otomatik acilis kapali')

    def bekle(beklenen):
        gelen = next(akim, None)
        if gelen != beklenen:
            raise ValueError(f'H6 sırası yanlış: {gelen!r} beklenen {beklenen!r}')

    bekle(GOP)
    bekle(HAZIR)
    otomatik = [next(akim, b'') for _ in range(4)]
    bekle(b'MASA KAYIT ACIK')
    for adim in adimlar():
        for _ in adim[4]:
            bekle(b'MASA KUYRUK')
            bekle(b'MASA ISLENDI')
        bolgeler = [next(akim, b'') for _ in range(4)]
        denetle(adim, bolgeler)
        if not adim[4] and bolgeler != otomatik:
            raise ValueError('İlk kare yanlış')
    bekle(b'MASA KAYIT KAPALI')
    bekle(None)
