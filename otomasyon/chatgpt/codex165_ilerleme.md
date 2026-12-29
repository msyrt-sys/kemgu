# Dalga 165 çalışma günlüğü

29 Aralık 2026, TSİ 11.09, ARM64, dal `codex/dalga165`, taban `854947278`.
Yerel derleyiciyle taban kapısı 14,22 sn, 1225 ölçüm, 12 açık kip kaydı.
Her seçimde `make -j1 -k test_secili TABAN=854947278` kullanıldı.
Yerel alt make sarmalayıcısı mevcut konak dosyasını koruyor. Markdown
seçiminde QEMU isteyen `calistir_bm_x86_belge15` kapsam dışı, ortak
önkoşulu `calistir_uretilenler` ayrıca koşuyor. Tam, geniş ve dayanıklılık
takımları yok. Matris süreç başına 2 GiB ve 10 sn sınırında.

## 1 · Yerler

11.13 · Altı başvuru yolu, yedi yöntem alıcısı, geçici işlev sonucu ve
yüksüz varyant. Bağlam gerektiren diğer geçiciler bölüm 3'te. Seçim ve
kısa matris geçti (19,22 sn, 1306 ölçüm). Üç sabit alıcı T022. Üç
küreselde C165-001, iki kipte de özgün değer değişmedi. Öğe alıcısının
örtük başvurusu belirsiz. Bozmalar bölüm 7'de.

## 2 · Yazma ve geri okuma

11.16 · 138 ek birleşim. Yazılan yol, özgün ad, kopya, ikinci başvuru,
ara değer ve komşu kontrolleri. C165-002 beş birleşimde tekil kaynakla
doğrulandı. Üçü -O0'da SIGSEGV, iç alan komşu denetimi -503. Çift
başvurulu kayıtlar süreç başına bir örnek. Seçim geçti, 65 türev
güncel, kısa kapı 16,42 sn, 1582 ölçüm, 28 açık kip kaydı.

## 3 · Bağlam

11.17 · 8 konum × 6 tip × 6 biçim. 240 belirli, 48 adet `bir()`
belirsiz. Ayrıca beklenen dönüş tipinden T çıkaran `üret<T>()` var.
C165-003 dört T001, C165-004 altı tanımsız LLVM simgesi. Konumdan
bağımsız clang tanısı saklandı. Seçim geçti, matris 29,00 sn, 2062
ölçüm, 48 açık kip kaydı.

## 4 · Sıra ve kısa devre

11.19 · İki dosya türünde 36 birleşim. Altı sıra deneyi, iki işleç,
iki sol değer ve üç sağ yan. C165-005 iki kısa devrede de yalnız
etiketli dosyada sıfıra bölme paniği. Seçim geçti, kısa matris
44,54 sn, 2134 ölçüm, 52 açık kip kaydı. Beş kökün küçük örnekleri
ayrıca tek tek denendi.

## 5 · Belirsizlikler

11.21 · `--gozlem` iki çalıştırmada bayt bayt aynı tabloyu verdi.
424 eski ve 51 yeni sorulu satırda 340 kabul, 135 ret ve 680 çalışma
gözlemi. Eski satırların 306'sı kabul, 118'i ret. Toplam 15 soru.
Seçim geçti, kısa matris 42,69 sn, 2134 ölçüm.

## 6 · Kökler

11.23 · C165-001…005 sırasıyla 3, 5, 4, 6 ve 2 birleşim.
Küçük örnekler, kurallar ve karşılıkları bulgular belgesinde.
20 yeni birleşim × 2 kip ve önceki 12 kayıt birebir eşleşti.
Seçim geçti, kısa matris 46,02 sn, 2134 ölçüm.

## 7 · Duyarlılık

11.26 · `make matris163_bozma` 123,70 sn, rc=0. Eski dört araç
denetimi ve dokuz LLVM bozması × iki kip yakalandı. Her bozma öncesi
aynı IR iki kipte doğru. Değişiklikler yalnız geçici ana.ll içinde.
Seçim geçti, kısa matris 42,87 sn, 2134 ölçüm.

## 8 · Kapılar

11.28 · Seçim geçti, kısa matris 51,03 sn. Sıra ekseninin altı
üyesini bellek içindeki kopyadan kaldırınca 36 yerine 24 görüldü ve
eksik aile denetimi reddetti. İstenen kapıların her biri rc=0.

| Hedef | Gözlem |
|---|---|
| `calistir_matris163` | 2134 ölçüm, 52 beklenen açık, yeni veya bayat yok |
| `calistir_kapi_kayit` | 973 farklı kapı, 94 gerekçeli istisna |
| `calistir_kapi_kapsam` | 631 çağrı kalıbı, 631 giriş |
| `calistir_kapi_butcesi` | 58 koşucu testinin 57'si geçti. ShellCheck kurulu olmadığından `kurulum_test.py` içindeki bir test atlandı. Ağdan indirme yapılmadı. |
| `calistir_uretilenler` | 65 güncel, 0 yenilendi. Üretilen tablo commiti gerekmiyor. |
| `calistir_belge_baglari` | 150 belge |
| `calistir_chatgpt_kopru` | Kart ve 322 test geçti. Bölüm 99 dahil 324 doğrulama satırı, 193,41 sn. |
| `lint` | 7,08 sn, uyarı yok |

## Ek havuz

11.31 · Yeni 111 girdi önce tek başına iki kipte geçti. Ardından
`make -j1 matris163_tam` 112,32 sn, rc=0, 15.443 ölçüm. Ek girdilerin
6398 kip sonucu doğru. 1963 beklenen ret, 52 açık kip kaydı, yeni veya
bayat yok. Taban ve genişletilmiş kısa kapı satırları tam matrisle
bütün sütunlarda eşleşti. C165-005 küçük örneğinden sabitsüre satırı
çıkarılınca her iki kip de çıkış 0 verdi.

11.32 · Ek havuz sonrası son konak seçimi rc=0, kısa matris 25,59 sn.
Üç TSV bölüm 8 ile birebir aynı. Belge bağları ve lint yeniden geçti.
Toplam yaklaşık 23 dakika. Taban farkı 15 dosya, hepsi görev kapsamında.
Derleyici, kök Makefile ve üretilen tablolar değişmedi. Yalnız yerel
commitler, birleştirme veya uzak depo işlemi yok.
