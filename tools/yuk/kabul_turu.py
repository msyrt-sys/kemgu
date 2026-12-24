"""Seri kabukta H5 turu. Gerçek kart ile QEMU aynı komutları ve sayaçları kullanır."""
from contextlib import nullcontext
import re

from masaustu_oyna import oyna


def dogrula(veri):
    if any(x in veri for x in (b'KEMGU EFI GIRIS', b'KEMGU-OS kabuk v0', b'PANIK:', b'KERNEL PANIC')):
        raise ValueError('Konuk yeniden açıldı veya panik verdi')
    return veri


def komut(s, satir, beklenen=b''):
    veri = dogrula(s.komut(satir, sure=40))
    if b'\nHATA ' in veri or beklenen not in veri:
        raise ValueError(f'{satir} beklenen yanıtı vermedi {veri[-200:]!r}')
    return veri


def alan(veri, desen):
    bulunan = re.findall(desen, veri, re.M | re.I)
    if len(bulunan) != 1:
        raise ValueError(f'Sayaç eksik veya yinelenmiş {veri[-300:]!r}')
    return tuple(map(int, bulunan[0]))


def ornek(s, oturum, tur):
    komut(s, 'cat /ram/'+oturum, b'\n'+oturum.encode()+b'\n')
    komut(s, 'dayanim 1', b'dayanim saniye 1\n')
    try:
        veri = dogrula(s.bekle(b'DAYANIM t=', sure=10)+s.bekle(b'\n', sure=5))
    finally:
        komut(s, 'dayanim dur', b'dayanim durdu\n')
    tik, heap, tcp, hata = alan(veri, rb'^DAYANIM t=(\d+) cekirdek_heap=(\d+) kullanici_heap=\d+ surec=1 '
                                      rb'tcp_acik=(\d+) tcp_biten=\d+ hata=(\d+)$')
    bilgi = komut(s, 'sistem durum')
    bos, fd, soket = alan(bilgi, rb'^SAYFA bos kullanilan tepe (\d+) \d+ \d+\nKAYNAK surec fd soket 1 (\d+) (\d+)$')
    ps = komut(s, 'ps -kaynak')
    pid, cpu, masa_fd = alan(ps, rb'^(\d+) \S+ (?:\S*/)?masaustu\.elf \d+ (\d+) \d+ (\d+) \d+$')
    if fd != masa_fd or not heap or not bos or hata:
        raise ValueError(f'Kaynak veya ağ hatası {bilgi[-240:]!r} {veri[-200:]!r}')
    return dict(tur=tur, oturum=oturum, konuk_ms=tik, cekirdek_heap=heap, bos_cerceve=bos,
                acik_fd=fd, tcp_yuva=tcp, soket=soket, pid=pid, cpu_us=cpu)


def yuk(s, tur, oturum, ssh, https, es=nullcontext):
    # SSH ve indir ayrı kullanıcı süreçleridir. Başarıyla sonlandıklarını da doğrula.
    with es():
        for ad, satir, cevap in (('ssh', ssh, b'DALGA41 SSH OK'), ('indir', https, b'indir tamam 17')):
            veri = komut(s, satir, b'\n'+cevap+b'\n')
            if not re.search(rb'\['+ad.encode()+rb'\.elf pid=\d+ cikis=0\]', veri):
                raise ValueError(f'{ad} süreci tamamlanmadı {veri[-200:]!r}')
    komut(s, 'cat /ram/indir87.bin', b'\nKEMGU87 HTTPS OK\n')
    komut(s, 'sil /ram/indir87.bin')
    yol = '/ram/'+oturum+'.txt'
    metin = f'tur-{tur}'
    komut(s, 'yaz '+yol+' '+metin)
    komut(s, 'cat '+yol, b'\n'+metin.encode()+b'\n')
    komut(s, 'sil '+yol)
    if b'\nHATA ' not in dogrula(s.komut('cat '+yol)):
        raise ValueError('Silinen dosya hâlâ okunuyor')
    oyna(s)
