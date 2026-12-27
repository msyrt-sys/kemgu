"""PCI seri ucu tıkanınca bayt düşmesin, ölü uç da çekirdeği bekletmesin.

`kem_uart.kem`deki iki işlev olduğu gibi alınır, port ve saat yerine sahteleri konur. Sahte saat her okumada 1 us ilerler.
"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

KAYNAK = Path('runtime/mimari/x86_64/kem_uart.kem')
SAHTE = """
küresel değişken bm_cevrim_us: tam64=1;
küresel değişken saat: tam64=0;
küresel değişken acilis: tam64=0;
küresel değişken yazilan: tam64=0;
küresel değişken kem_uart_pci_port: tam64=4096;
çıplak işlev bm_tsc_oku() -> tam64 { saat=saat+1; ver saat; }
çıplak işlev dma_soluklan() { }
çıplak işlev kem_uart_oku(a: tam64) -> tam32 { eğer saat>=acilis { ver 32; } ver 0; }
çıplak işlev kem_uart_yaz(a: tam64,b: tam32) { yazilan=yazilan+1; }
"""
ANA = """
işlev main() -> tam32 {
    güvensiz {
        // Her bayttan sonra 20 ms dolu kalan canlı uç: hiçbir bayt düşmez.
        değişken i: tam32=0;
        iken i<50 { kem_uart_pci_yaz(65); acilis=saat+20000; i=i+1; }
        eğer yazilan!=50 veya kem_uart_pci_dusen!=0 { ver 1; }
        // Ölü uç: 1000 baytın toplam beklemesi tek sınırdır.
        değişken bas: tam64=saat;
        acilis=saat+1000000000; i=0;
        iken i<1000 { kem_uart_pci_yaz(65); i=i+1; }
        eğer yazilan!=50 veya kem_uart_pci_dusen!=1000 { ver 2; }
        eğer saat-bas>110000 { ver 3; }
        // Uç açılınca yazma sürer ve yeniden beklenir.
        acilis=0; kem_uart_pci_yaz(65);
        acilis=saat+20000; kem_uart_pci_yaz(65);
        eğer yazilan!=52 veya kem_uart_pci_dusen!=1000 { ver 4; }
    }
    ver 42;
}
"""


def govde(s, bas, son):
    i = s.index(bas)
    return s[i:s.index(son, i)]


def kos(s, derleyici):
    k = SAHTE + govde(s, 'çıplak işlev kem_uart_bos_bekle(', 'çıplak işlev kem_uart_port_yaz(')
    k += ''.join(re.findall(r'(?m)^küresel değişken kem_uart_pci_(?:tikali|dusen).*\n', s))
    k += govde(s, 'çıplak işlev kem_uart_pci_yaz(', 'çıplak işlev kem_uart_pci_kur(') + ANA
    with tempfile.TemporaryDirectory(dir='build', prefix='uart-') as td:
        w = Path(td)
        (w/'u.kem').write_text(k, encoding='utf-8')
        ir = subprocess.run([derleyici, '--llvm', w/'u.kem'], capture_output=True, check=True, timeout=60).stdout
        subprocess.run(['clang', '-w', '-x', 'ir', '-', '-x', 'none', 'build/kdl_runtime.o', '-lm', '-lpthread', '-o', w/'u.exe'],
                       input=ir, check=True, timeout=120)
        return subprocess.run([w/'u.exe'], timeout=60).returncode


def main():
    derleyici = sys.argv[1]
    s = KAYNAK.read_text(encoding='utf-8')
    assert kos(s, derleyici) == 42, 'Tıkanma kuralı bozuk'
    for ad, eski, yeni, beklenen in (
            ('kısa bekleme', 'bos_bekle(port,100000)', 'bos_bekle(port,2000)', 1),
            ('ölü uçta her bayta bekleme', 'eğer kem_uart_pci_tikali veya', 'eğer', 3),
            ('açılan uç unutulur', '{ kem_uart_pci_tikali=yanlış; }', '{ }', 4)):
        assert s.count(eski) == 1, ad
        rc = kos(s.replace(eski, yeni), derleyici)
        assert rc == beklenen, (ad, rc)
        print('Sabotaj yakalandı:', ad)
    print('PCI seri tıkanması: 20 ms dolu uçta kayıp 0, ölü uçta toplam bekleme bir sınır')


if __name__ == '__main__':
    main()
