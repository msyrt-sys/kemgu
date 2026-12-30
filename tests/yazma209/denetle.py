"""Yazma işi sonrası bağımsız bölüm okuyucusu."""
from dalga12_fat import Fat


def denetle(v, isler):
    fs = Fat(v.read())
    kok = fs.directory(fs.root)
    assert 'A' not in kok
    blok = bytes(range(256))*16
    ilk = list(range(16))
    t = 209
    for i in range(isler['rastgele']):
        t = t*48271%2147483647
        ilk[t%16] = i
    assert fs.get('B') == b''.join(bytes([i])+blok[1:] for i in ilk)
    for d in range(4):
        yol = f'D{d}'
        adlar = {'.','..'} | {f'M{i}' for i in range(d,isler['dizin'],4)}
        for i in range(d,isler['akis'],4):
            adlar.add(f'S{i}')
            assert fs.get(f'{yol}/S{i}') == b''.join(bytes([(i+j)&255])+blok[1:] for j in range(64))
        assert set(fs.get(yol)) == adlar
    print('İçerik OK', isler['akis']*262144)
