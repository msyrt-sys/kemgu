"""ARM RAMFB pikselleri ve virtio-sound WAV kaydı için bağımsız kâhin."""
from pathlib import Path

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga29_ciz_kahin import model
from dalga29_ses_kahin import olc
from dalga29_wav_cal_kahin import wav
from psf_kahin import screendump


def cizim(w, c, q):
    c.komut('ekran ciz', b'')
    gen, yuk, px = screendump(q.f, w / 'ciz.ppm', q.response)
    assert (gen, yuk) == (640, 400)
    beklenen = model(128, 112)
    kesit = b''.join(px[y * gen * 3:y * gen * 3 + 128 * 3] for y in range(128, 240))
    assert kesit == beklenen, 'RAMFB çizim bölgesi Python piksel modelinden farklı'
    c.komut('ekran olcek 1', b'')
    _, _, px = screendump(q.f, w / 'temiz.ppm', q.response)
    assert not any(px[128 * gen * 3:240 * gen * 3]), 'Ekran sıfırlama çizimi bırakmış'


def ses(w, c, q):
    agac = q.call('human-monitor-command', {'command-line': 'info qtree'})
    assert 'dev: virtio-sound-device' in agac
    c.komut('cal SES/BOZUK.WAV', b'HATA WAV PCM bicimi\n')
    c.komut('cal SES/IYI.WAV 101', b'HATA cal ses duzeyi 0..100\n')
    c.komut('cal SES/IYI.WAV 75', b'CAL PCM cerceve 12000\n')
    q.call('quit')
    assert c.surec.wait(timeout=8) == 0
    genlik = olc(w / 'kayit.wav', 1500, (4300, 4700))
    print(f'ARM virtio-sound WAV çıkışı 1500 Hz, tepe {genlik}', flush=True)


def kos(w, imaj):
    iyi = wav()
    bozuk = iyi[:20] + b'\x03\x00' + iyi[22:]
    with kabuk_ac(w, imaj, True, dosyalar={'SES': {'IYI.WAV': iyi, 'BOZUK.WAV': bozuk}},
                 ek=('-audiodev', f'wav,id=ses,path={w / "kayit.wav"},out.frequency=48000',
                     '-device', 'virtio-sound-device,audiodev=ses')) as (c, q, _):
        cizim(w, c, q)
        ses(w, c, q)
    with kabuk_ac(w.with_name(w.name + '-aygitsiz'), imaj) as (c, _, __):
        c.komut('ekran ciz', b'HATA ramfb yok\n')
        c.komut('cal SES/IYI.WAV', b'HATA virtio-sound aygiti yok\n')


if __name__ == '__main__':
    with calisma_dizini(prefix='d30-medya-') as td:
        w = Path(td)
        hatalar = []
        for ad in ('kemgu', 'codegen'):
            try:
                imaj = derle(w / ad, Path('build') / ad, Path('build/kem_os_comb.kem'))
                kos(w / (ad + '-kos'), imaj)
            except Exception as e:
                print(f'{ad}: {e!r}', flush=True)
                hatalar.append(e)
        assert not hatalar, hatalar
