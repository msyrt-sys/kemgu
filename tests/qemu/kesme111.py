"""ARM64 kabuğunda ön plandaki ELF seriden Ctrl+C ile kesilir (G242). Sözleşme x86 kabuğununkidir: `^C` satırı,
yakalanamayan sonlandırma, çıkış 143. Kabuk ve arka plan işleri sürer, ham olay isteyen uygulama baytı kendisi alır."""
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from surec_elf import derle

ELF = 'kesme111'
SON = b'^C\n'+ISTEM


def kes(s, komut, hazir, son=SON):
    s.yaz(f'{komut}\n'.encode())
    s.bekle(hazir)
    s.yaz(b'\x03')
    b = s.bekle(son)
    assert b'ISLEYICI' not in b, (komut, b)
    s.komut('sonuc', b'143\n')


def adim(s, pid):
    return int(re.search(rf'^{pid} hazir \S+ (\d+)$'.encode(), s.komut('ps'), re.M)[1])


def erken_girdi(w, img):
    # [D-1385] Seri tamponu istemden önce açılır; istem yazıldıktan sonra açılırsa bekleyen harf silinir.
    with kabuk_ac(w/'erken', img, erken=b'pwd\necho merhaba\n', ek=('-no-reboot',),
                  isaret=ISTEM+b'pwd\n/\n'+ISTEM+b'echo merhaba\nmerhaba\n'+ISTEM) as (s, q, _):
        q.call('quit')
    print('istemden önce yazılan iki satır eksiksiz', flush=True)


def kos(w, img, elf, cekirdek):
    ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'virtio-net-device,netdev=n0')
    with kabuk_ac(w/f'vm{cekirdek}', img, True, dosyalar={'bin': {ELF+'.elf': elf}}, ag=ag,
                  ek=('-no-reboot', '-smp', str(cekirdek), '-device', 'virtio-keyboard-device')) as (s, q, _):
        on = f'baslat {ELF} '
        kes(s, on+'hesap', b'KESME HESAP\n')
        kes(s, on+'okuma', b'KESME OKUMA\n')
        kes(s, on+'boru', b'KESME BORU\n')
        kes(s, on+'yakala', b'KESME YAKALA\n')
        # Sekiz ELF kaydı var. Kesilen süreç kaydını, çerçevelerini ve kapısını bırakmasa sıradakiler açılmazdı.
        for i in range(10):
            kes(s, on+('okuma' if i % 2 else 'hesap'), b'KESME OKUMA\n' if i % 2 else b'KESME HESAP\n')
        print(f'{cekirdek} vCPU: hesap, kabul ve boru beklemesi, işleyicili süreç kesildi', flush=True)

        # Hat: kesilen aşama hattı bitirir, sonraki aşama koşmaz.
        s.yaz(f'{on}sessiz | wc -l\n'.encode())
        s.bekle(b'wc -l\n')
        s.yaz(b'\x03')
        s.bekle(b'^C\nHATA boru asamasi cikis 143\n'+ISTEM)
        s.komut('sonuc', b'143\n')
        s.yaz(f'echo a | {on}sessiz\n'.encode())
        s.bekle(b'sessiz\n')
        s.yaz(b'\x03')
        s.bekle(b'^C\nHATA boru asamasi cikis 143\n'+ISTEM)
        s.komut(f'{on}yaz | wc -l', b'1\n')

        # Alt süreç: ön planı alan çocuk kesilir, ebeveyn sürer. Borudaki çocuk ebeveyni kesilince uç kapanır.
        s.yaz(f'{on}onplan\n'.encode())
        s.bekle(b'KESME HESAP\n')
        s.yaz(b'\x03')
        s.bekle(b'^C\nCOCUK CIKIS 143\n'+ISTEM)
        s.komut('sonuc', b'0\n')
        s.yaz(f'{on}kapi\n'.encode())
        s.bekle(b'KAPI TUTULU\n')
        s.yaz(b'\x03')
        s.bekle(b'^C\nKAPI BOS\nCOCUK CIKIS 143\n'+ISTEM)
        s.yaz(f'{on}yetim\n'.encode())
        s.bekle(b'KESME YETIM\n')
        s.yaz(b'\x03')
        b = s.bekle(b'YETIM BITTI\n')
        assert b.startswith(b'^C\n'), b
        s.komut('pwd', b'/\n')
        print(f'{cekirdek} vCPU: iki yönlü hat, ön plan çocuğu ve borudaki çocuk', flush=True)

        # Arka plan işi ön plandaki kesmeden etkilenmez, kabuk da istemdeki Ctrl+C ile kapanmaz.
        pid = int(re.search(rb'pid=(\d+)', s.komut(on+'sessiz &'))[1])
        ilk = adim(s, pid)
        kes(s, on+'hesap', b'KESME HESAP\n')
        s.yaz(b'\x03')
        s.bekle(b'^C\n'+ISTEM)
        s.komut('sonuc', b'130\n')
        s.komut('pwd', b'/\n')
        ikinci = adim(s, pid)
        assert ikinci > ilk, ('arka plan işi durdu', ilk, ikinci)
        # Arka plandaki hat da kabuğun işidir: istemden sonra gelen Ctrl+C onu bitirmez.
        no = int(re.search(rb'IS %(\d+)', s.komut(on+'gec | wc -c &'))[1])
        s.yaz(b'\x03')
        s.bekle(b'^C\n'+ISTEM)
        s.komut('sonuc', b'130\n')
        s.komut(f'onplan %{no}', b'4\n')
        # Öne alınan iş ön plandır.
        s.yaz(f'onplan %{pid}\n'.encode())
        s.bekle(b'\n')
        s.yaz(b'\x03')
        b = s.bekle(ISTEM)
        assert b.startswith(b'^C\n'), b
        s.komut('sonuc', b'143\n')
        assert not re.search(rf'^{pid} '.encode(), s.komut('ps'), re.M)
        print(f'{cekirdek} vCPU: arka plan işi sürdü ({ilk} -> {ikinci} adım), öne alınınca kesildi', flush=True)

        # Ctrl+C öncesi yazılan atılır, sonrası kabuğa kalır.
        s.yaz(f'{on}hesap\n'.encode())
        s.bekle(b'KESME HESAP\n')
        s.yaz(b'cop')
        s.yaz(b'\x03pwd\n')
        s.bekle(b'^C\n'+ISTEM+b'pwd\n/\n'+ISTEM)
        # Okunmayan girdi tamponu doldurunca da kesilir.
        s.yaz(f'{on}hesap\n'.encode())
        s.bekle(b'KESME HESAP\n')
        s.yaz(b'x'*6000+b'\x03')
        s.bekle(b'HATA seri girdi dolu\n^C\n'+ISTEM, sure=40)
        # Yavaş okuyan programa giden 20.000 bayt eksiksiz ulaşır.
        veri = bytes(97+i*i % 26 for i in range(20000))
        ozet = 0
        for x in veri:
            ozet = (ozet*31+x) % 1000003
        s.yaz(f'{on}seri\n'.encode())
        s.bekle(b'KESME SERI\n')
        s.yaz(veri+b'.')
        s.bekle(f'SERI {len(veri)} {ozet}\n'.encode()+ISTEM, sure=60)
        s.yaz(f'{on}ham\n'.encode())
        s.bekle(b'KESME HAM\n')
        s.yaz(b'\x03')
        s.bekle(b'HAM 3\n'+ISTEM)
        s.komut('sonuc', b'7\n')
        print(f'{cekirdek} vCPU: önceden yazılan, dolu tampon, 20.000 bayt girdi ve ham uygulama', flush=True)
        q.call('quit')


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): ARM64 ön plan ELF kesmesi')
    else:
        with TemporaryDirectory(dir='build', prefix='k111-') as tmp:
            w = Path(tmp).resolve()
            elf = w/(ELF+'.elf')
            derle(sys.argv[1], Path('tests/qemu/kesme111.kem'), elf, arm=True)
            erken_girdi(w, Path('build/kem_os.img').resolve())
            for n in (1, 4):
                kos(w, Path('build/kem_os.img').resolve(), elf.read_bytes(), n)
