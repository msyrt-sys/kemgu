"""AC97 bulunmayan ARM konuğunda virtio-sound tonunu WAV kaydından ölç."""

from pathlib import Path
from traceback import print_exc

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga29_ses_kahin import olc
from dalga31_ton_kahin import etkin_sure


def ton_kos(w, imaj, komut, hz, ms):
    kayit = w / 'ton.wav'
    ses = ('-audiodev', f'wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16',
           '-device', 'virtio-sound-device,audiodev=ses')
    with kabuk_ac(w, imaj, ek=ses) as (c, q, _):
        agac = q.call('human-monitor-command', {'command-line': 'info qtree'})
        assert 'dev: virtio-sound-device' in agac and 'ac97' not in agac.lower()
        hata = b'HATA ton 20..10000 Hz 10..5000 ms\n'
        c.komut('ton 19 250', hata)
        c.komut('ton 750 5001', hata)
        c.komut('ton 750 250 1', hata)
        c.komut(komut, f'TON {hz} Hz {ms} ms\n'.encode())
        q.call('quit')
        assert c.surec.wait(timeout=8) == 0
    genlik = olc(kayit, hz, (6500, 7500))
    olculen = etkin_sure(kayit)
    assert abs(olculen - ms) < 15, (olculen, ms)
    print(f'ARM VIRTIO TON OK {hz} Hz genlik={genlik} süre={olculen:.2f}/{ms} ms', flush=True)


def kos(w, imaj):
    w.mkdir()
    ton_kos(w / 'ton750', imaj, 'ton 750 250', 750, 250)
    ton_kos(w / 'ton1600', imaj, 'ton 1600 375', 1600, 375)
    with kabuk_ac(w / 'aygitsiz', imaj) as (c, _, __):
        c.komut('ton 750 250', b'HATA virtio-sound aygiti yok\n')


if __name__ == '__main__':
    with calisma_dizini(prefix='d32-arm-ton-') as td:
        w = Path(td).resolve()
        hatalar = []
        for ad in ('kemgu', 'codegen'):
            try:
                imaj = derle(w / ad, Path('build') / ad, Path('build/kem_os_comb.kem'))
                kos(w / (ad + '-kos'), imaj)
            except Exception as e:
                print_exc()
                hatalar.append((ad, str(e)))
        assert not hatalar, hatalar
