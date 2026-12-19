"""Çekirdeğin saf BAR birleştirmesini aynı boyut hesabıyla iki derleyicide çalıştır."""
from pathlib import Path
import subprocess

from calisma_dizini import calisma_dizini


def dene(kod):
    bas = kod.index('işlev pci_bar_cifti(')
    son = kod.index('işlev pci_bar_olc(', bas)
    with calisma_dizini(prefix='bar-', soket=False) as tmp:
        p = Path(tmp) / 'bar.kem'
        p.write_text('kullan drivers::pci::yapilandirma::{ bar_boyu64 };\n' + kod[bas:son] + '''
// Python: hex((64<<32)|0x100000), hex((1<<64)-16384), hex((1<<64)-(1<<33)).
işlev main() -> tam32 {
 değişken tum: dtam64=(4294967295 olarak dtam64)<<32;
 değişken boy: tam64=bar_boyu64(tum|(0xffffc004 olarak dtam64)) olarak tam64;
 eğer boy!=16384 { ver 1; }
 eşleş pci_bar_cifti(0x100004,64,boy) { hata(e)=>{ver 2;} tamam(a)=>{eğer a!=0x4000100000 {ver 3;}} }
 eşleş pci_bar_cifti(4,4294967295,boy) { hata(e)=>{eğer değil metin_esit(e,"PCI BAR ust yarisi bozuk") {ver 4;}} tamam(a)=>{ver 5;} }
 eşleş pci_bar_cifti(20,0,boy) { hata(e)=>{} tamam(a)=>{ver 6;} }
 eşleş pci_bar_cifti(4,0,48) { hata(e)=>{} tamam(a)=>{ver 7;} }
 değişken buyuk: tam64=bar_boyu64((4294967294 olarak dtam64)<<32) olarak tam64;
 eğer buyuk!=8589934592 {ver 8;}
 ver 0;
}
''', encoding='utf-8')
        subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', p], check=True)


if __name__ == '__main__':
    dene(Path('runtime/mimari/x86_64/kem_bellek_harita.kem').read_text(encoding='utf-8'))
