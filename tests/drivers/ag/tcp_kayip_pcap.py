"""Kapanmış QEMU kaydında konuk TCP yeniden iletim sayacını doğrula."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re

from ag_es import ES_IP, ES_MAC, KONUK_IP
from ag_tcp_kahin import MAC, MASKE
from pcap_oku import pcap_kayitlari


@dataclass
class Akis:
    ilk_sira: int
    gorulen: bytearray
    kapandi: bool = False
    syn_tekrar: int = 0
    veri_tekrar: int = 0
    fin_tekrar: int = 0

    def isle(self, paket, uzunluk):
        ofset = (paket.sira - self.ilk_sira) & MASKE
        syn = bool(paket.bayrak & 2)
        fin = bool(paket.bayrak & 1)
        son = ofset + uzunluk + syn + fin
        assert son <= len(self.gorulen), ("TCP sıra alanı taşması", ofset, son)
        if syn:
            assert ofset == 0, ("TCP SYN sıra numarası değişti", ofset)
        if fin:
            assert son == len(self.gorulen), ("TCP FIN sıra numarası", son, len(self.gorulen))
            self.kapandi = True
        # QEMU kaydında yeni çerçeveler de yer değiştirebilir. Yalnız
        # daha önce gerçekten görülen sıra aralığı yeniden iletimdir.
        if any(self.gorulen[ofset:son]):
            if syn:
                self.syn_tekrar += 1
            elif fin:
                self.fin_tekrar += 1
            else:
                self.veri_tekrar += 1
        self.gorulen[ofset:son] = b"\x01" * (son - ofset)


def say(paketler, aktarim_boylari):
    akislar = {}
    for paket in paketler:
        if (paket.protokol, paket.kaynak, paket.hedef, paket.ip_kaynak,
                paket.ip_hedef, paket.hedef_port) != (6, MAC, ES_MAC, KONUK_IP, ES_IP, 9001):
            continue
        assert not paket.bayrak & 4, "Konuk bağlantıyı RST ile kapattı"
        uzunluk = len(paket.yuk) - 4 * (paket.yuk[12] >> 4)
        # SYN ve FIN birer sıra numarası tüketir. Yalın ACK sıra alanı tüketmez.
        if uzunluk == 0 and not paket.bayrak & 3:
            continue
        akis = akislar.get(paket.kaynak_port)
        if akis is None:
            assert paket.bayrak & 2, ("TCP başlangıcı kayıtta yok", paket.kaynak_port)
            indeks = len(akislar)
            assert indeks < len(aktarim_boylari), ("beklenmeyen TCP akışı", paket.kaynak_port)
            akis = akislar[paket.kaynak_port] = Akis(paket.sira, bytearray(aktarim_boylari[indeks] + 2))
        akis.isle(paket, uzunluk)

    assert len(akislar) == len(aktarim_boylari), ("TCP aktarım sayısı", len(akislar), len(aktarim_boylari))
    assert all(akis.kapandi for akis in akislar.values()), "TCP FIN kayıtta yok"
    assert all(0 not in akis.gorulen for akis in akislar.values()), "TCP sıra alanında boşluk var"
    return (sum(akis.syn_tekrar for akis in akislar.values()),
            sum(akis.veri_tekrar for akis in akislar.values()),
            sum(akis.fin_tekrar for akis in akislar.values()))


def dogrula(pcap, seri):
    assert seri.endswith("Sistem kapatılıyor.\n"), "Konuk kapanış olayı kayıtta yok"
    konuk = re.findall(r"^TCP tekrar red hata (\d+) 0 0$", seri, re.MULTILINE)
    assert len(konuk) == 1, ("TCP konuk sayacı", konuk)
    with pcap.open("rb") as dosya:
        syn, veri, fin = say(pcap_kayitlari(dosya), (65536, 4 * 1024 * 1024))
    toplam = syn + veri + fin
    assert toplam == int(konuk[0]) and toplam > 0, (
        f"TCP yeniden iletim farkı konuk={konuk[0]} pcap={toplam} (SYN={syn} veri={veri} FIN={fin})")
    return toplam, syn, veri, fin


def main():
    from ag_tcp_kayip import kos

    ayrac = argparse.ArgumentParser(description=__doc__)
    ayrac.add_argument("dizin", type=Path)
    dizin = ayrac.parse_args().dizin.resolve()
    # Mevcut akış/kayıp kâhini S5 ile QEMU çıkışını bekler ve SHA-256'yı denetler.
    kos(dizin)
    pcap = dizin / "tcp-kayip.pcap"
    seri = (dizin / "dalga12.seri").read_text(encoding="utf-8")
    toplam, syn, veri, fin = dogrula(pcap, seri)
    print(f"TCP PCAP OK konuk=pcap={toplam} SYN={syn} veri={veri} FIN={fin}", flush=True)


if __name__ == "__main__":
    main()
