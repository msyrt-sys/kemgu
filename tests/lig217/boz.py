"""Aynı geçici kaynak içinde her dış girişe bir yerel ve derlenebilir bozma."""
import re
import subprocess as sp

from lig import ISLER, bagla, kaynak, kem

BOZ = {
    'bagac': ('z[i] = 1;', 'z[i] = 2;'),
    'kara': ('d+a[3*p+2]', 'd'),
    'oncelik': ('z[n-i] = a[0]', 'z[n-i] = a[i-1]'),
    'olay': ('256*x[i]', '512*x[i]'),
    'lru': ('adet == 128', 'adet == 64'),
    'bfs': ('z[0] = 1', 'z[0] = 2'),
    'yol': ('en+x[u*n+j]', 'en+x[u*n+j]+1'),
    'topo': ('a[v] = a[v]-1', 'a[v] = a[v]+1'),
    'lcs': ('çapraz+1', 'çapraz+2'),
    'canta': ('j >= x[i]', 'j > x[i]'),
    'huffman': ('t = t+x[i]', 't = t+x[i]+1'),
    'lz4': ('z[k+j] = x[i+j]', 'z[k+j] = x[i]'),
    'crc': ('c >> 8', 'c >> 7'),
    'adler': ('v+u', 'v+u+1'),
    'sanal': ('v & 65535', 'v & 15'),
    'ifade': ('çarpım*v', 'çarpım+v'),
    'sozcuk': ('tür = 2;', 'tür = 1;'),
    'csv': ('c = -2;', 'c = -1;'),
    'markdown': ('z[k] = 101;', 'z[k] = 102;'),
    'fark': ('en = en+1', 'en = en+2'),
    'arama': ('z[k] = i+1-m', 'z[k] = i-m'),
    'bulanik': (')/9;', ')/8;'),
    'sobel': ('u+v;', 'u-v;'),
    'ses': ('3*x[i]', '2*x[i]'),
    'fft': ('v*z[q+1]', 'u*z[q+1]'),
    'seyrek': ('a[j]*b[y[j]]', 'a[j]*b[i]'),
    'lu': ('çarpan*z[k*n+j]', 'çarpan*z[k*n+j]*0.5'),
    'kume': ('tur < 6', 'tur < 1'),
    'karar': ('<= a[p]', '> a[p]'),
    'parcacik': ('b[i]-1;', 'b[i]-2;'),
    'yasam': ('t == 3', 't == 4'),
    'sudoku': ('a[r] | a[c] | a[h]', 'a[r] | a[c] | a[h] | 2'),
    'satranc': ('p*128+q', 'q*128+p'),
    'carp': ('elde = t/10000', 'elde = t/10001'),
}


def boz(d):
    if BOZ.keys() != set(ISLER):
        raise ValueError('Bozma kümesi eksik')
    s = kaynak()
    for ad, (eski, yeni) in BOZ.items():
        m = re.search(r'^işlev '+ad+r'\(.*?^}', s, re.M | re.S)
        if not m or m[0].count(eski) != 1:
            raise ValueError((ad, eski))
        s = s[:m.start()]+m[0].replace(eski, yeni)+s[m.end():]
    exe = bagla(d, 'boz', kem(d, s, 'boz'))
    for i, ad in enumerate(ISLER):
        p = sp.run([exe, str(i), '0', d/f'{ad}1.bin'], capture_output=True, encoding='utf-8', timeout=5)
        if p.returncode != 3 or not p.stderr.startswith(f'FARK {i} ') or p.stdout:
            raise ValueError((ad, p.returncode, p.stdout, p.stderr))
        print('KIRMIZI', ad, p.stderr.strip())
