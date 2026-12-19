"""Host arayüzüne bağlanmayan bir QEMU hub'ında tek çerçeveyi ölçer."""
from pathlib import Path
import json
import re
import socket
import struct
import threading
import time

from bekle import bekle, qmp_baglan
from arm_deney_derle import deney_derle
from arm_blok_kahin import kos, hizlandirici
from calisma_dizini import calisma_dizini


def dene(dizin, imaj, hiz):
    pcap = dizin / 'kapali.pcap'
    seri = dizin / 'seri'
    mac = '52:54:00:20:00:01'
    # İkinci hub ucu yalnız yerel bir soket çiftine yazar. Alıcı bu 60 baytı saklar.
    # [D-882] G31 (24 meşgul süreçle 4/12 kırmızı, ölçüldü). KÖK: konuk tek çerçevesini gönderip "SON" basıyor ve
    # KENDİNİ KAPATIYOR; yük altında QEMU, çerçeveyi hub'dan `stream` ucuna geçiren ana döngü adımını çalıştırmadan
    # çıkıyordu. Kırmızı turlarda pcap'te 60 bayt VAR (konuk gönderdi), akış BOŞ (`b''`). İki düzeltme birlikte:
    #   (1) `-no-shutdown`: konuk kapanınca QEMU çıkmaz, durur → ana döngü çerçeveyi iletir;
    #   (2) alıcı QEMU koşarken ayrı iş parçacığında okur; `kos(bekle=...)` çerçeve gelene kadar QEMU'yu öldürmez.
    #   (3) asıl kök: `stream` ucu ana döngüde EŞZAMANSIZ bağlanır — konuk o arada çerçeveyi gönderirse çerçeve
    #       kaybolur (1+2 ile 15 sn bekleyince bile gelmedi: 6/16 zaman aşımı, yük ~75). QEMU `-S` ile başlar,
    #       uç bağlanınca QMP `cont`. Önceden bağlı soket çifti (`addr.type=fd`) tek başına YETMEDİ (4/12).
    #   Sonuç 16/16 (yük ~83). Sabotaj: `-S` kaldırılınca 3/12 kırmızı → koruyan `-S` + gecikmeli `cont`.
    #   `info network` denetimini kaldırmak 12/12 YEŞİL kaldı (QMP gidiş-dönüşü ana döngüye bağlanma fırsatı
    #   veriyor); denetim savunma amaçlı tutuluyor, tek başına koruyucu olduğu ÖLÇÜLMEDİ.
    alici, qemu_ucu = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    qmp_yol = dizin / 'q.sock'
    fd = qemu_ucu.fileno()
    donanim = ['-display', 'none', '-kernel', str(imaj), '-global', 'virtio-mmio.force-legacy=false',
               '-netdev', 'hubport,id=kapali,hubid=20',
               '-netdev', f'stream,id=alici,server=off,addr.type=fd,addr.str={fd}',
               '-netdev', 'hubport,id=alici-port,hubid=20,netdev=alici',
               '-device', f'virtio-net-device,netdev=kapali,mac={mac}',
               '-object', f'filter-dump,id=yakala,netdev=kapali,file={pcap}', '-no-shutdown',
               '-S', '-qmp', f'unix:{qmp_yol},server=on,wait=off']
    sonuc = {}
    olay = threading.Event()

    def oku():
        try:
            alici.settimeout(15)
            with alici.makefile('rb') as akim:
                bas = akim.read(4)
                assert len(bas) == 4, ('çerçeve başlığı eksik', bas)
                boy, = struct.unpack('!I', bas)
                assert boy == 60, boy
                sonuc['yerel'] = akim.read(boy)
        except Exception as e:   # ana akışta yeniden fırlatılır
            sonuc['hata'] = e
        finally:
            olay.set()

    def baslat():
        # QEMU `-S` ile DURAKLATILMIŞ başlar. `stream` ucu ana döngüde eşzamansız bağlanır (önceden bağlı fd'de
        # bile); `info network` bağlı ucu `type=stream,unix:` olarak, bağlanmamışı `connection error` ya da boş
        # gösterir (ölçüldü). Konuk ANCAK uç bağlandıktan sonra çalıştırılır (`cont`).
        try:
            bitis = time.monotonic() + 10
            # bind ile listen arasındaki aralıkta soket henüz hazır değildir.
            with qmp_baglan(qmp_yol, None, sure=10) as q, q.makefile('rw') as f:
                def yanit():
                    kalan = bitis - time.monotonic()
                    if kalan <= 0:
                        raise TimeoutError('QMP başlatma süresi doldu')
                    q.settimeout(kalan)
                    return json.loads(f.readline())

                selam = yanit()
                assert 'QMP' in selam, selam

                def komut(x):
                    f.write(json.dumps(x) + '\n')
                    f.flush()
                    while True:
                        r = yanit()
                        assert 'error' not in r, r
                        if 'return' in r:
                            return r['return']

                komut({'execute': 'qmp_capabilities'})
                bekle('stream ucu', lambda: komut({'execute': 'human-monitor-command',
                      'arguments': {'command-line': 'info network'}}),
                      lambda bilgi: re.search(r'alici: index=\d+,type=stream,unix:', bilgi),
                      sure=bitis - time.monotonic())
                komut({'execute': 'cont'})
        except Exception as e:
            sonuc['baslat_hata'] = e
            olay.set()

    with alici, qemu_ucu:
        okuyucu = threading.Thread(target=oku, daemon=True)
        okuyucu.start()
        threading.Thread(target=baslat, daemon=True).start()
        kos(donanim, seri, 'ARM YALITIM (?:SON|HATA)', 15, hiz=hiz, pass_fds=(fd,), bekle=olay)
        qemu_ucu.close()   # QEMU çıktı; yerel kopya da kapanınca okuyucu EOF görür, asılmaz
        okuyucu.join(20)
    assert olay.is_set(), 'okuyucu bitmedi'
    if 'baslat_hata' in sonuc:
        raise sonuc['baslat_hata']
    if 'hata' in sonuc:
        raise sonuc['hata']
    yerel = sonuc['yerel']

    assert b'ARM YALITIM SON' in seri.read_bytes()
    b = pcap.read_bytes()
    sira = {bytes.fromhex('d4c3b2a1'): '<', bytes.fromhex('a1b2c3d4'): '>'}[b[:4]]
    assert struct.unpack_from(sira+'I', b, 20)[0] == 1  # Ethernet
    assert struct.unpack_from(sira+'II', b, 32) == (60, 60)
    beklenen = bytes.fromhex('020000000002') + bytes.fromhex(mac.replace(':','')) + bytes.fromhex('88b5')
    assert yerel == b[40:] == beklenen + bytes(range(21, 67))
    print(f'{hiz} QEMU hub 20, bir NIC, dış bağlantı 0, pcap içinde 1 × 60 bayt')


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-ag-yal-') as klasor:
        imaj=deney_derle(Path(klasor), 'arm_ag_yalitim_konuk.kem')
        for hiz in ['tcg']+(['kvm'] if hizlandirici()=='kvm' else []):
            with calisma_dizini(prefix='arm-ag-yak-') as td:
                dene(Path(td), imaj, hiz)
