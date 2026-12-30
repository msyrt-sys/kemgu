"""Yavaş ağın iki ayrı bekleme noktası. Gerçek süre aşımlarını kısa kapıdan ayrı ölç."""
from senaryo import ON, URL, istek, sonuc, tamam, yanit
from smp_kahin import sayac


def ek(c, es, dosya):
    yardim = sonuc(c, 'ssh', c.komut('baslat ssh --yardim'), 0)
    assert [s.split()[1] for s in yardim.splitlines()] == ['[-i', '-L', '--yeniden', 'kopyala']
    assert all('kullanici@ana_makine[:port]' in s for s in yardim.splitlines())

    c.basla(f'baslat indir {URL}/hedef veri/alti.txt')
    with istek(es, '/hedef') as s:
        s.sendall(yanit(kod=302, ek='Location: :\r\n'))
        b = sonuc(c, 'indir', c.bitir(), 1)
        assert b == ('desteklenmeyen URL semasi\nindir hata -22\n'
                     'İstek geçersiz. Yönlendirmeyi ve hedef dosyayı denetleyin.\n'), b

    # Yanıtı hiç başlatmayan eş ve ilk parçada duran eş aynı tanıyı vermeli.
    for yol, ilk in [('/baslik', b''), ('/govde', yanit(ON, boy=1024))]:
        c.basla(f'baslat indir {URL}{yol} veri/alti.txt')
        with istek(es, yol) as s:
            once = sayac(c.q, c.w, c.tik)
            if ilk:
                s.sendall(ilk)
            b = sonuc(c, 'indir', c.bitir(sure=35), 1)
            tik = sayac(c.q, c.w, c.tik)-once
            assert b == 'indir hata -110\nZaman aşımı. Ağ bağlantısını denetleyip yeniden deneyin.\n', b
            assert tik >= 950, (yol, tik)
            print(c.ad, yol, 'zaman aşımı', tik, 'tık')

    # Süre aşımı sonrasında tam sınırdaki yeni indirme açılabilmeli.
    veri = bytes(range(128))
    c.basla(f'baslat indir --bildirim {URL}/tam veri/bildirim')
    with istek(es, '/tam') as s:
        s.sendall(yanit(veri))
        b = sonuc(c, 'indir', c.bitir(), 0)
        assert b == tamam(veri)+'\n', b
    dosya['bildirim'] = veri
    assert c.komut('sync') == ''
    print(c.ad, 'SSH yardımı, yönlendirme hatası, 128 bayt ve eski dosya doğru')
