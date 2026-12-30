"""Ad, kaynak bozması (eski, yeni) ya da None, IR bozması (düzenli ifade, yeni) ya da None. Hepsi kırmızı vermeli."""
BOZMALAR = [
    ('döngü önü sınır denetimi hep geçer', None, (r'(%\d+ = )icmp slt i64 %\d+, %\d+\n(  %\d+ = and i1)', r'\1icmp eq i64 0, 0\n\2')),
    ('128 bit çarpımın alt yarısı', None, (r'(= lshr i128 %\w+, )64', r'\g<1>63')),
    ('biriktirme: tamponun boyu iki kez sayılmaz', ('*np = n; *bp = b; *ap = t;', '*np = ns; *bp = b; *ap = t;'), None),
    ('biriktirme: yerinde uzama her zaman', ('eğer p + eski_n != blok + 24 + *up veya *up + fark > *kp { ver yanlış; }', 'eğer *up + fark > *kp { ver yanlış; }'), None),
    ('dört parça: ikinci boy atlanır', ('kem_metin_ekle(yeni olarak tam64, a, na), b, nb)', 'kem_metin_ekle(yeni olarak tam64, a, na), b, na)'), None),
    ('memcpy: son sözcükten sonrası da yazılır', ('        iken i + 8 <= n {\n            oku = oku + 8;', '        iken i < n {\n            oku = oku + 8;'), None),
    ('NUL arama: yüksek bitli bayt NUL sanılır', (' & (~w) & ', ' & '), None),
    ('metin_bayt: NUL ötesi okunur', ('eğer kem_nul_ara(s olarak tam64, ii) != ii { ver 0 olarak tam8; }', ''), None),
    ('yuva: büyümüş bölge de saklanır', ('eğer *sp != 0 veya *kp != 65536 { ver yanlış; }', ''), None),
    ('yuva: blok sıfırlanmaz', ('    *up = 0;\n    değişken bsp', '    değişken bsp'), None),
    ('yuva: yer yokken geri verilmez', ('eğer y <= 1 { ver 0 olarak *tam8; }', 'eğer y >= 0 { ver 0 olarak *tam8; }'), None),
    ('kapalı döngü: tur dönmez', ('    kem_tur_don(ba, ma, kem_tur_oku(ma + 24));', ''), None),
    ('kapalı döngü: işaretten geriye dönülür', ('    kem_tur_yaz(blok + 16, kul);', '    kem_tur_yaz(blok + 16, kul - 64);'), None),
    ('iç simge: makine komutunun çağırdığı', None, (r'define (i64 @asmden_cagrilan)', r'define internal \1')),
]
