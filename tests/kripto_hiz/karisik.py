"""karisik.inc: mertebesi 8L'yi bölen ama L olmayan anahtarlarla, denklemi yine sağlayan imzalar."""
import hashlib
from tablo import p, d, L, B, xr, add, dbl
def carp(k, P):
    R = (0, 1)
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R
def kod(P): return (P[1] | (P[0] & 1) << 255).to_bytes(32, 'little')
# 8. mertebeden bir nokta: eğrideki rastgele bir noktanın L katı.
y = 2
while True:
    y += 1
    x2 = (y*y-1)*pow(d*y*y+1, -1, p) % p
    if pow(x2, (p-1)//2, p) != 1: continue
    T = carp(L, (xr(y), y))
    if carp(4, T) != (0, 1): break
print('// karisik.py üretir: karışık anahtar, ileti, imza, temiz anahtar, imza temiz anahtarla geçerli mi')
print('static const char *KARISIK[][5] = {')
for i, t in enumerate((1, 2, 4)):
    a = int.from_bytes(hashlib.sha512(b'a%d' % i).digest(), 'little') % L
    A = carp(a, B); K = add(A, carp(t, T)); r = 12345 + i; R = carp(r, B); m = 0
    while True:
        ileti = m.to_bytes(4, 'little')
        k = int.from_bytes(hashlib.sha512(kod(R) + kod(K) + ileti).digest(), 'little') % L
        if k % 8 == 0: break
        m += 1
    s = (r + k*a) % L
    k2 = int.from_bytes(hashlib.sha512(kod(R) + kod(A) + ileti).digest(), 'little') % L
    print('  {"%s","%s",\n   "%s","%s","%d"},' % (kod(K).hex(), ileti.hex(), (kod(R) + s.to_bytes(32, 'little')).hex(), kod(A).hex(), k2 == k))
print('};')
