"""Gerçek QEMU HDA üzerinde bağımsız örnek ve yazmaç denetimi."""
from io import BytesIO
from pathlib import Path
import re
import struct
import sys
import wave

from dalga44_hda_qemu import cevaplar, mmio, qemu_pty, uefi_komutu, SeriKosucu, usb_hazirla
from calisma_dizini import calisma_dizini
from dalga43_surec import CEKIRDEK, cekirdek_derle


def dalga(hiz, pcm):
    b = BytesIO()
    with wave.open(b, 'wb') as w:
        w.setparams((2, 2, hiz, 0, 'NONE', ''))
        w.writeframes(pcm)
    return b.getvalue()


def dogrula(yol, hiz, pcm):
    with wave.open(str(yol)) as w:
        assert w.getparams()[:3] == (2, 2, hiz)
        ham = w.readframes(w.getnframes())
    ilk = ham.find(pcm[:128])
    assert ilk >= 0 and ilk % 4 == 0 and not any(ham[:ilk]), (ilk, len(ham))
    assert ham[ilk:ilk+len(pcm)] == pcm, 'PCM örnek farkı'
    assert not any(ham[ilk+len(pcm):]), 'sonda yinelenen dönem'
    print(hiz, len(pcm)//4, 'stereo çerçeve, fark 0, gecikme', ilk//4, flush=True)


def deney(w, hiz, msi='on'):
    # İki ayrı doğrusal dizi. Tam halkadan uzun ve son dönemi kısmi.
    n = 24001
    pcm = b''.join(struct.pack('<hh', (i*71+1)%30001-15000, (i*53)%32003-16000) for i in range(n))
    esp, _ = usb_hazirla(w, {}, dosyalar={'ses.wav': dalga(hiz, pcm), 'kisa.wav': b'RIFF', 'hiz.wav': dalga(32000, pcm)})
    yol = w / f'{hiz}-{msi}.wav'
    komut = uefi_komutu(w) + [
        # TCG'de HDA zamanı, konak iş sırasından bağımsız olarak komutlarla ilerlesin.
        '-icount', 'shift=3,sleep=off',
        '-no-reboot', '-nic', 'none', '-device', 'qemu-xhci,id=x',
        '-drive', f'file={esp.disk},if=none,id=boot,format=raw',
        '-device', 'usb-storage,bus=x.0,drive=boot,bootindex=1',
        '-audiodev', f'wav,id=s,path={yol},out.frequency={hiz},out.channels=2,out.format=s16',
        '-device', f'intel-hda,id=h,msi={msi}', '-device', 'hda-output,audiodev=s']
    with qemu_pty(w, komut) as (p, q, hedef):
        with yol.with_suffix('.jsonl').open('w', encoding='utf-8') as log, SeriKosucu(hedef, log) as c:
            q.call('cont')
            c.bekle()
            kok = '/diskler/usb0p2/veri/'
            assert b'HATA WAV' in c.komut('ses cal '+kok+'kisa.wav')
            assert b'HATA WAV PCM 16 bit' in c.komut('ses cal '+kok+'hiz.wav')
            assert b'HATA ses seviye' in c.komut('ses seviye 101')
            assert b'HDA_SEVIYE 60' in c.komut('ses rapor')
            assert b'HDA_SEVIYE 100' in c.komut('ses seviye 100')
            sonuc = c.komut('ses cal '+kok+'ses.wav', sure=18)
            assert f'CAL PCM cerceve {n}\n'.encode() in sonuc, sonuc[-600:]
            h, = [d for b in q.call('query-pci') for d in b['devices'] if d.get('qdev_id') == 'h']
            bar = next(r['address'] for r in h['regions'] if r['bar'] == 0)
            sd = bar + 128 + (mmio(q, bar, 'h') >> 8 & 15)*32
            assert mmio(q, sd, 'b') & 3 == 0 and not mmio(q, bar+32, 'w')
            assert mmio(q, sd+8, 'w') == 4*8192 and mmio(q, sd+12, 'h') == 3
            assert mmio(q, sd+18, 'h') == (0x4011 if hiz == 44100 else 0x11)
            assert 0 < mmio(q, sd+4, 'w') < 4*8192
            # CORB fiilleri, RIRB yanıtları ve WAV ayrı kanıtlardır.
            fiiller = cevaplar(q, bar, w)
            assert (0, 1, 0x70500) in fiiller
            assert (0, 3, 0x70740) in fiiller
            assert (0, 2, 0x70610) in fiiller
            assert (0, 2, 0x20000 | mmio(q, sd+18, 'h')) in fiiller
            rapor = c.komut('ses rapor')
            assert b'HDA_ELD' not in rapor
            assert b'HDA_PIN 3 EAPD yok' in rapor, rapor
            kip = 'MSI' if msi == 'on' else 'yoklama'
            olay = (n+2047)//2048 + 2
            assert re.search(fr'HDA_AKIS {kip} LPIB [1-9][0-9]* IOC {olay}\n'.encode(), rapor), rapor
            assert b'HATA ses ton' in c.komut('ses ton 0 500')
            assert b'HDA_SEVIYE 0' in c.komut('ses seviye 0')
            assert b'CAL PCM cerceve 24000' in c.komut('ses ton 1000 500')
            c.komut('ses ton 400 3000', isaret=b'HDA_AKIS basladi Hz 48000\n')
            assert b'HDA_AKIS durduruldu' in c.komut('ses dur', sure=3)
            assert not mmio(q, sd, 'b') & 2
            assert b'zaten durdu' in c.komut('ses dur')
        q.call('quit')
        assert p.wait(timeout=10) == 0
    dogrula(yol, hiz, pcm)


# QEMU hda-duplex yalnız hat girişi sunar. İkinci bir örnek ağaçta
# ADC 2 → karıştırıcı 3 → hat 4 / mikrofon 5. Yalnız giriş 1 ve %80 VREF geçer.
MIKROFON = """
    eğer adres==1 {
        eğer no==1 ve fiil==3840 ve veri==4 { ver 0x20004; }
        eğer no==1 ve fiil==1797 ve veri==0 { ver 0; }
        eğer no==2 {
            eğer fiil==3840 ve veri==9 { ver 0x100101; }
            eğer fiil==3840 ve veri==14 { ver 1; }
            eğer fiil==3842 { ver 3; }
            eğer fiil==512 ve veri==17 { ver 0; }
            eğer fiil==1798 ve veri==16 { ver 0; }
        }
        eğer no==3 {
            eğer fiil==3840 ve veri==9 { ver 0x20010a; }
            eğer fiil==3840 ve veri==14 { ver 2; }
            eğer fiil==3842 { ver 0x0504; }
            eğer fiil==3840 ve veri==13 { ver 0x1008; }
            eğer fiil==0x371 ve veri==8 { ver 0; }
        }
        eğer no==4 veya no==5 {
            eğer fiil==3840 ve veri==9 { ver 0x400000; }
            eğer fiil==3840 ve veri==12 { ver 0x1020; }
            eğer fiil==3868 ve no==4 { ver 0x800000; }
            eğer fiil==3868 ve no==5 { ver 0xa00000; }
            eğer fiil==1799 ve no==5 ve veri==36 { ver 0; }
        }
        ver -1;
    }
"""

MIKROFON_SINA = """
    eşleş hda_agac_oku(h,1,1,1,doğru,yanlış) {
        hiç=>{}
        değer(c)=>{
            eğer c.yol.pin==5 ve c.yol.cevirici==2 ve hda_codec_kayit(h,c,c.yol) {
                dizi_ekle(satirlar,"ADC 2 mikrofon 5");
            }
        }
    }
"""


def eld_yanitlari():
    # python3 -c 'print(len(b"KEMGU G6"), (16+len(b"KEMGU G6"))//4)'
    # QEMU'da HDMI yok. Adres 0 gerçek kalır, adres 2 için okuma yanıtları üret.
    ad = b'KEMGU G6'
    eld = bytearray(20) + ad
    eld[0], eld[2], eld[4] = 2 << 3, (len(eld)-4)//4, len(ad) | 0x60
    tablo = ','.join(map(str, eld))
    return """
    eğer adres==2 {
        eğer no==0 ve fiil==3840 ve veri==0 { ver 0x8086280b; }
        eğer no==0 ve fiil==3840 ve veri==4 { ver 0x10001; }
        eğer no==1 ve fiil==3840 ve veri==5 { ver 1; }
        eğer no==1 ve fiil==3840 ve veri==4 { ver 0x20005; }
        eğer no>=2 ve no<=6 {
            eğer fiil==3840 ve veri==9 { ver 0x400200; }
            eğer fiil==3840 ve veri==12 { ver 0x90; }
            eğer fiil==3849 {
                eğer no==2 { ver 0x80000000; }
                ver 0xc0000000;
            }
            eğer fiil==3886 ve veri==8 { ver 64; }
            eğer fiil==3887 ve veri>=0 ve veri<28 {
                değişken eld: Dizi<tam32> = [""" + tablo + """];
                eğer no==3 ve veri==2 { ver 0x80000004; }
                eğer no==4 ve veri==23 { ver eld[veri] olarak tam64; }
                eğer no==5 ve veri==20 { ver 0x8000001b; }
                ver 0x80000000|(eld[veri] olarak tam64);
            }
        }
        ver -1;
    }
"""


def hata_deneyi(w, derleyici, kaynak):
    # Yalnız geçici çekirdek. 100, 200 ve 300 ms ayrı arıza noktalarıdır.
    kod = kaynak.read_text(encoding='utf-8')
    for eski, yeni in [
        ('değişken maske: tam32=kem_mmio_oku16(h.bar+14)&32767;',
         MIKROFON_SINA+'değişken maske: tam32=(kem_mmio_oku16(h.bar+14)&32767)|4;'),
        ('h.corb=(h.corb+1)&255;', MIKROFON+eld_yanitlari()+'h.corb=(h.corb+1)&255;'),
        ('kem_mmio_yaz16(h.bar+72,h.corb);',
         'güvensiz { eğer değil deneme_sus { kem_mmio_yaz16(h.bar+72,h.corb); } }'),
        ('işlev hda_pcm_sur(', 'küresel değişken deneme_sus: mantıksal=yanlış;\nişlev hda_pcm_sur('),
        ('eğer değil hda_dma_uygun(dma,HDA_PCM_SAYFA,kem_mmio_oku16(bar)) {',
         """güvensiz { deneme_sus=p.cerceve==4800; }
    değişken uygun: mantıksal=hda_dma_uygun(dma,HDA_PCM_SAYFA,kem_mmio_oku16(bar));
    eğer p.cerceve==9600 {
        eğer değil hda_dma_uygun(4294967296,9,1) veya değil hda_dma_uygun(4294930432,9,0)
            veya hda_dma_uygun(4294934528,9,0) { ver hata("DMA sinir deneyi"); }
        uygun=hda_dma_uygun(4294967296,9,0);
    }
    eğer değil uygun {"""),
        ('kem_fiz_yaz8(sd,6);\n    değişken tamamlanan',
         'eğer p.cerceve!=14400 { kem_fiz_yaz8(sd,6); }\n    değişken tamamlanan'),
    ]:
        assert kod.count(eski) == 1, eski
        kod = kod.replace(eski, yeni)
    hedef = w / kaynak.name
    hedef.write_text(kod, encoding='utf-8')
    cekirdek_derle(w, derleyici, hedef)
    esp, _ = usb_hazirla(w, {})
    komut = uefi_komutu(w) + [
        # TCG'de HDA zamanı, konak iş sırasından bağımsız olarak komutlarla ilerlesin.
        '-icount', 'shift=3,sleep=off',
        '-no-reboot', '-nic', 'none', '-device', 'qemu-xhci,id=x',
        '-drive', f'file={esp.disk},if=none,id=boot,format=raw',
        '-device', 'usb-storage,bus=x.0,drive=boot,bootindex=1',
        '-audiodev', 'none,id=s', '-device', 'intel-hda,id=h', '-device', 'hda-output,audiodev=s']
    with qemu_pty(w, komut) as (p, q, hedef):
        with (w/'hata.jsonl').open('w', encoding='utf-8') as log, SeriKosucu(hedef, log) as c:
            q.call('cont')
            c.bekle()
            rapor = c.komut('ses rapor')
            assert b'ADC 2 mikrofon 5' in rapor, rapor
            assert b'HDA_CIKIS 3 2' in rapor, rapor
            assert [s for s in rapor.splitlines() if s.startswith(b'HDA_ELD')] == [b'HDA_ELD 2 pin 6 KEMGU G6'], rapor
            print('HDMI ELD beş pin, tek geçerli ad', flush=True)
            for ms, tani in [(100, 'codec zaman asimi'), (200, 'BDL 64 bit DMA gerekli'), (300, 'LPIB sabit')]:
                r = c.komut(f'ses ton 500 {ms}', sure=5)
                assert f'HATA HDA_AKIS {tani}\n'.encode() in r, r[-180:]
                print(tani, flush=True)
            assert b'CAL PCM cerceve 19200' in c.komut('ses ton 500 400', sure=5)


if __name__ == '__main__':
    with calisma_dizini(prefix='ses65-') as tmp:
        w = Path(tmp)
        cekirdek_derle(w, sys.argv[1], CEKIRDEK)
        deney(w, 44100)
        deney(w, 48000)
        deney(w, 48000, "off")
        hata_deneyi(w, sys.argv[1], CEKIRDEK)
