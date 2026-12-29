"""Masaüstü ses aktarımının iki ucu. Bir kare iki işaretli 16 bit örnektir."""
import math
import struct
import wave


def konuk_pcm(c, aygit, parca):
    ad, sn, sol, sag = parca
    kayit = c.sayi('ks_muzik_kayit')
    assert kayit, (aygit, ad, 'akış yok')
    # k.ll, MuzikKayit. Seçimlik etiketi, hizalı MuzikAkis içinde veri ve cerceve.
    # struct.calcsize("<8xQ8xQQ") = 40. Sessiz HDA son eki veri alanına dahil değil.
    etiket, adres, kare = struct.unpack('<B23xQ8xI', c.mem(kayit, 44))
    assert etiket == 0 and adres and kare == sn * 48000, (aygit, ad, etiket, adres, kare)
    veri = c.mem(adres, kare * 4)
    assert c.sayi('ks_muzik_kayit') == kayit and len(veri) == kare * 4
    # İlk parçayı kullanıcı keser. Sonraki ikisinin DMA örnekleri tam olmalı.
    # AC97 düzeyi mikserde, HDA doğrudan DMA üzerinde uygular.
    duzey = 90 if aygit == 'hda' and ad != 'a.wav' else 100

    def kanal(hz, genlik, i):
        return int(round(genlik * math.sin(math.tau * hz * i / 48000)) * duzey / 100)

    for i, ornek in enumerate(struct.iter_unpack('<hh', veri)):
        beklenen = kanal(sol, 5000, i), kanal(sag, 6000, i)
        assert ornek == beklenen, (ad, i, ornek, beklenen)
    return kare


def ses_kontrol(kayit, aygit, parcalar, ornekler):
    with wave.open(str(kayit), 'rb') as dosya:
        assert (dosya.getframerate(), dosya.getsampwidth(), dosya.getnchannels()) == (48000, 2, 2)
        veri = list(struct.iter_unpack('<hh', dosya.readframes(dosya.getnframes())))
    assert len(ornekler) == len(parcalar) == 3
    assert ornekler == [sn * 48000 for _, sn, _, _ in parcalar], ornekler
    boy = 960
    dalgalar = {
        hz: [(math.sin(math.tau * hz * n / 48000), math.cos(math.tau * hz * n / 48000))
             for n in range(boy)]
        for _, _, sol, sag in parcalar for hz in (sol, sag)
    }

    def genlik(veri, hz, kanal):
        s = sum(ornek[kanal] * sin for ornek, (sin, cos) in zip(veri, dalgalar[hz]))
        c = sum(ornek[kanal] * cos for ornek, (sin, cos) in zip(veri, dalgalar[hz]))
        return math.hypot(s, c) * 2 / boy

    kesitler = [[] for _ in parcalar]
    for bas in range(0, len(veri) - boy + 1, boy):
        kesit = veri[bas:bas+boy]
        for i, (_, _, sol, sag) in enumerate(parcalar):
            x, y = genlik(kesit, sol, 0), genlik(kesit, sag, 1)
            if x > 1900 and y > 2250 and abs((y / x) - 1.2) < 0.1:
                kesitler[i].append((bas, x))
    print('PCM', aygit, 'konuk kare', ornekler, 'WAV kare', len(veri),
          '20 ms kesit', [len(k) for k in kesitler], flush=True)
    assert all(kesitler), [len(k) for k in kesitler]
    assert len(kesitler[1]) >= 40 and len(kesitler[2]) >= 40, [len(k) for k in kesitler]
    # AC97 akışları art arda yazar. Bir ölçüm bloğu iki parçanın sınırını içerebilir.
    for onceki, sonraki in zip(kesitler, kesitler[1:]):
        assert onceki[0][0] < sonraki[0][0] and onceki[-1][0] <= sonraki[0][0], kesitler
    for parca in kesitler[1:]:
        if aygit == 'hda':
            assert abs(parca[len(parca)//2][1] - 4500) <= 40, parca
        else:
            assert parca[len(parca)//2][1] < 4900, parca

    # Kesitlerin iki sınıra denk gelmesi kare sayısını vermez. İlk ortak
    # sıfır geçişinden başlayıp her iki kanalı son kareye kadar karşılaştır.
    son = 0
    for (_, _, sol, sag), n, kesit in zip(parcalar[1:], ornekler[1:], kesitler[1:]):
        merkez = kesit[len(kesit)//2][0]
        tepe = [genlik(veri[merkez:merkez+boy], hz, k) for k, hz in enumerate((sol, sag))]
        bas = tam_akis(veri, n, sol, sag, tepe, max(son, kesit[0][0]-boy), kesit[0][0]+boy)
        son = bas + n
        print('PCM tam', aygit, sol, sag, bas, son, n, flush=True)


def tam_akis(veri, adet, sol, sag, tepe, ilk, son):
    # HDA'da iki yuvarlama, AC97'de ayrıca mikser nicelemesi. Her biri
    # en çok bir S16 birimi. Genliği yukarıdaki spektrum sınar.
    def eslesir(i, v):
        return all(abs(a - b * math.sin(math.tau * hz * i / 48000)) <= 3
                   for a, b, hz in zip(v, tepe, (sol, sag)))

    for bas in range(ilk, min(son, len(veri)-1)):
        if not eslesir(0, veri[bas]) or not eslesir(1, veri[bas+1]):
            continue
        assert bas + adet <= len(veri), ('eksik PCM', sol, adet, len(veri)-bas)
        for i in range(adet):
            assert eslesir(i, veri[bas+i]), ('PCM farkı', sol, i, veri[bas+i])
        return bas
    raise AssertionError(('PCM başlangıcı yok', sol, ilk, son))
