"""Derleme öncesinde yalnız geçici birleşik konuğa sayaçları ekle."""
from pathlib import Path
import sys


def ekle(kod):
    alanlar = 'sabit_us olay_us oku yaz al gonder yanki sayfa fizik kim cubuk'
    kod += ''.join(f'\nküresel değişken hiz173_{ad}: tam64=0;\n' for ad in alanlar.split())
    for nokta, ek in (
        ('eğer bm_cevrim_us == 0 {', '''
        eğer olay==0 { hiz173_sabit_us=hiz173_sabit_us+(us olarak tam64); }
        değilse { hiz173_olay_us=hiz173_olay_us+(us olarak tam64); }'''),
        ('bm_bellek_kopyala(veri,a,n);', 'eğer n==4096 { hiz173_oku=hiz173_oku+4096; }'),
        ('eğer a%8==0 ve n%8==0 ve n>0 {', 'eğer n==4096 { hiz173_yaz=hiz173_yaz+4096; }'),
        ('işlev kxs_bellek_sifirla(', 'hiz173_sayfa=hiz173_sayfa+(adet olarak tam64);'),
        ('kxm_y64(kayit+KXS_CR3_OFS,taban);', 'hiz173_fizik=hiz173_fizik+taban; hiz173_kim=hiz173_kim+kxs_pid_son;'),
        ('ksv_sunulan_piksel=ksv_sunulan_piksel+gen*yuk;', '''
            eğer y>=776 { hiz173_cubuk=hiz173_cubuk+gen*yuk; }
            değilse eğer y+yuk>776 { hiz173_cubuk=hiz173_cubuk+gen*(y+yuk-776); }'''),
        ('işlev ag_tx_kopyala(', 'hiz173_gonder=hiz173_gonder+(n olarak tam64);'),
        ('işlev ag_tel_ac(', 'hiz173_al=hiz173_al+(boy olarak tam64);'),
        ('işlev ag_tcp_yankila(', 'hiz173_yanki=hiz173_yanki+(n olarak tam64);'),
    ):
        if kod.count(nokta) != 1:
            raise ValueError((nokta, kod.count(nokta)))
        i = kod.index(nokta)
        if nokta.startswith('işlev'):
            i = kod.index('\n', i)
        kod = kod[:i]+'\n    '+ek+'\n    '+kod[i:]
    return kod


if __name__ == '__main__':
    p = Path(sys.argv[1]).resolve()
    if p.name != 'comb.kem' or not p.is_relative_to(Path('build').resolve()):
        raise ValueError(p)
    p.write_text(ekle(p.read_text(encoding='utf-8')), encoding='utf-8', newline='')
