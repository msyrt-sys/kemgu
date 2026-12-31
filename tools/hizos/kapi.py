"""H6 bütçeleri. TCG süresi donanım hızı değildir, zamanla eleme yok."""
from kiyas import oranlar
from olc import kos


def tavan(ad, deger, sinir):
    if not 0 < deger <= sinir:
        raise ValueError(f'{ad} = {deger}, beklenen aralık (0, {sinir}]')


def denetle(s):
    oranlar(s)
    # c33f5e2a8, QMP screendump RGB verisinin saat çubuğu dışındaki SHA-256 değeri.
    beklenen = {
        'fare': 'c1cb33025ff306ed7b4750e404a7ce70a29e902fdc2b7ff6e10d754d04b20cd8',
        'surukle': '6867ac9efe79c1a4053347dae1671f940e896e8f30c1a829ed1e1e69373c6411',
        'tus': 'd287a88a621997b3d0aa65d44596399b644dd300f0e46051ceb485234e466f03',
        'kaydir': 'be0f4f6cc265eb6cd64dbe82c33b466e40be5271930a211dd41773ba42749495',
    }
    for ad, kat in dict(fare=2, surukle=6, tus=4, kaydir=20).items():
        k = s[ad]
        assert 0 <= k['cubuk'] <= 1280*24
        assert k['rgb'] == beklenen[ad], (ad, k['rgb'])
        tavan(ad+'.piksel', k['piksel'], kat*k['degisen'])
    tavan('kaydir.govde', s['kaydir']['govde'], 4_000_000)
    # is.elf yükleri ve yeni pencere: kuruluş 8+3+2048+256, kapanışta 10 tablo sayfası (dalga 210'dan önce memset'ti, sayılmazdı).
    assert s['baslat']['sayfa'] == 8+3+2048+256+10, s['baslat']
    tavan('tcp_tur.konsol', s['tcp_tur']['konsol']+1, 9_000_001)   # sıfır olabilir
    asamalar = ('ovmf_efi', 'cekirdek', 'tarama', 'masaustu')
    a = s['acilis']
    assert sum(s[k]['komut'] for k in asamalar) == a['komut']
    assert abs(sum(s[k]['pay'] for k in asamalar)-1) < .0001
    tavan('sabit_us', a['sabit_us'], 500_000)
    tavan('fat', a['fat'], 2_000_000)
    tavan('zincir', a['zincir'], 27_000_000)
    # Bütün kare için saat ve kesme payı bırak. Asıl onarımı iki
    # simgenin toplamı da korur, birinden öbürüne iş taşımak yetmez.
    tavan('kaydir.glif', s['kaydir']['glif'], 800_000)
    tavan('kaydir.toplam', s['kaydir']['govde']+s['kaydir']['glif'], 5_100_000)
    tavan('tus.irq_sunum', s['tus']['irq_sunum'], 2_000_000)
    for ad, alan in [('fare', 8192), ('surukle', 510000), ('tus', 30000), ('kaydir', 500000)]:
        k = s[ad]
        tavan(ad+'.piksel', k['piksel'], alan)
        assert k['bayt'] == 4*k['piksel'] and 0 < k['degisen'] <= k['piksel']
    komut = dict(ovmf_efi=2_000_000_000, cekirdek=40_000_000, tarama=150_000_000,
                 masaustu=360_000_000, acilis=2_500_000_000, fare=2_000_000, surukle=16_000_000,
                 tus=3_000_000, kaydir=25_000_000, baslat=32_000_000, pid=80_000, boru=400_000,
                 heap=110_000, tur=2_000_000, sayfa=900_000, grup_8=250_000_000, grup_32=960_000_000,
                 tcp_al=3_200_000, tcp_gonder=500_000, tcp_tur=35_000_000)
    for n, limit in [(1, 200_000), (8, 750_000), (32, 2_500_000)]:
        ad = f'sec_{n}'
        assert s[ad]['secim'] == 4096 and s[ad]['yuva'] == n
        komut[ad] = limit
    for ad, n in dict(baslat=1, pid=256, boru=64, heap=1024, tur=16, sayfa=1).items():
        assert s[ad]['adet'] == n
    tavan('tur.donus', s['tur']['donus'], s['tur']['komut'])
    assert s['tur']['dilim'] >= 17 and s['grup_8']['surec'] == 8
    assert s['grup_32']['surec'] == 32 and s['grup_32']['grup'] == 4
    for aygit in ('nvme0', 'ahci0', 'usb0'):
        for duzen in ('sirali', 'daginik'):
            for yon in ('oku', 'yaz'):
                ad = f'{aygit}_{duzen}_{yon}'
                k = s[ad]
                assert k['bayt'] == k['dma_kopya_B'] == 32768
                assert k['istek'] == 8 and k['istek_B'] == 4096
                komut[ad] = 9_000_000 if aygit == 'usb0' else 6_000_000
    for ad in ('tcp_al', 'tcp_gonder'):
        k = s[ad]
        assert k['bayt'] == s['tcp_tur']['yanki_B'] == 65536
        assert k['veri_cercevesi'] == k['yanki_bekleme'] == 47 and k['ucus_B'] == 1400
        assert 0 < k['doluluk'] <= 1 and k['bayt'] <= k['dma_kopya_B'] < 80000
    assert komut.keys() == s.keys()
    for ad, limit in komut.items():
        tavan(ad, s[ad]['komut'], limit)


def boz(s):
    for ad, alan, deger in [('acilis', 'fat', 51_065_686), ('kaydir', 'glif', 1_635_448),
                            ('tus', 'bayt', 1), ('nvme0_daginik_oku', 'istek', 1),
                            ('tcp_al', 'veri_cercevesi', 1), ('pid', 'komut', 0),
                            ('usb0_sirali_yaz', 'dma_kopya_B', 65536), ('sec_32', 'secim', 1),
                            ('fare', 'piksel', 98), ('surukle', 'piksel', 435232),
                            ('tus', 'piksel', 12544), ('kaydir', 'piksel', 428800),
                            ('kaydir', 'govde', 3_032_312+2_511_072), ('baslat', 'sayfa', 3594),
                            ('tcp_tur', 'konsol', 36_393_401), ('tus', 'rgb', '0'*64)]:
        try:
            kayit = {**s[ad], alan: deger}
            if alan == 'piksel':
                kayit['bayt'] = 4*deger
            denetle({**s, ad: kayit})
        except (AssertionError, ValueError):
            continue
        raise AssertionError((ad, alan, 'bozma kaçtı'))


if __name__ == '__main__':
    sonuc = kos()
    denetle(sonuc)
    boz(sonuc)
    print('HIZ173 OK, 35 ölçüm ve 16 olumsuz denetim')
