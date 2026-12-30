On proje tek KEMGU komut satırı girişinde çalışıyor.
57 Python karşılaştırması hem tek çağrıda hem çerçeveli akışta geçti.
Yerel HTTP için beş TCP alışverişi, günlük için sekiz açılış doğrulandı.
İlk ve son koşuda sıkıştırma 5634 → 453 µs, arama 1118 → 542 µs, depo 514 → 175 µs.
Örnek kapısı geçti. Seçili takım, tabanda da tekrarlanan Hız185 sayaç farkında durdu.

# Dalga 234 ölçümleri

[Çalıştırma kılavuzu](../../belgeler/ornekler/README.md) ve
[ilerleme günlüğü](../../otomasyon/chatgpt/codex234_ilerleme.md).

## Önce ve sonra

ARM64 Linux, clang -O2 ve Python 3.12. Süreler mikrosaniye cinsinden.
İlk ölçüm 59bb6fee6, son algoritma d49ea4262. Paylaşılan makinede
`taskset -c 5` ile bir ısınma ve 11 tekrarın en küçüğü alındı.
Süreç açma ve derleme dışarıda, boru aktarımı, çerçeve ve yanıt dahil.
Her yanıtta durum, uzunluk ve içerik Python hesabıyla karşılaştırıldı.
K/P oranının birden büyük olması KEMGU'nun daha uzun sürdüğünü gösterir.

| Araç | Girdi baytı | İlk K | Son K | Son Python | K/P | K satır | Python satır |
|---|---:|---:|---:|---:|---:|---:|---:|
| ara | 26405 | 1117,869 | 542,374 | 209,026 | 2,59 | 18 | 5 |
| json | 7260 | 563,879 | 270,659 | 471,398 | 0,57 | 41 | 2 |
| csv | 18005 | 795,962 | 799,434 | 1167,647 | 0,68 | 61 | 8 |
| sun | 40 | 4,576 | 4,720 | 4,992 | 0,95 | 55 | 12 |
| depo | 7020 | 513,607 | 174,754 | 108,098 | 1,62 | 98 | 13 |
| sik | 21800 | 5634,484 | 453,222 | 603,831 | 0,75 | 51 | 3 |
| ifade | 719 | 19,424 | 19,664 | 412,389 | 0,05 | 73 | 21 |
| hamle | 64 | 16,368 | 16,192 | 807,658 | 0,02 | 95 | 79 |
| isin | 3 | 191,682 | 194,162 | 9352,867 | 0,02 | 57 | 18 |
| birim | 13 | 3,744 | 3,984 | 5,824 | 0,68 | 43 | 15 |

[Ölçüm betiği](../../tests/ornek234/olc.py) tam girdileri ve sayma yöntemini
içerir. Yeniden üretmek için depo kökünde
`taskset -c 5 python3 -B tests/ornek234/olc.py` çalıştır. Satırlar boş
ve yorum satırları hariç proje modülü ile Python işlevini sayar. Ortak
komut satırı kodu, taşıyıcı ve ithal edilen kitaplıkların gövdeleri hariçtir.
KEMGU'da HTTP istemcisi, kalıcı kayıt ve koşu açma aynı modüle dahildir.
Sürelerde HTTP yanıtı üretimi, bellekte depo işlemleri ve sıkıştırma
ölçülür. Gerçek ağ, dosyaya ekleme ve geri açma ayrıca işlevsel sınandı.
Kısa girdilerde boru maliyeti baskın olabilir. Sonuçlar bu yük ve
uygulamalara özgüdür.

## Ek turlar

İlk K/P sıralamasında sıkıştırma 9,26, arama 5,35, depo 4,73.
İkinci turda koşuları bayt dizisinden okumak 579 µs, satırları
`bol_metin` ile ayırmak 484 µs, tam anahtarı zincirde doğrulamak 196 µs
verdi. Çakışan 8 ve 20 anahtarlarının bağımsız kalması ayrıca sınandı.

İkinci turun en büyük oranları arama 2,54, depo 2,01 ve JSON 1,18 oldu.
Üçüncü turda JSON dizgilerini bayt dizisinde taramak 249 µs, günlüğü
`bol_metin` ile okumak 163 µs sürdü. İlk üçlüdeki sıkıştırma da yeniden
denendi. Aynı kod noktasını geçici metin ayırmadan karşılaştırmak 407 µs
verdi. Aramada ayrı ayrı metin eklemek 478 µs ile %3 eşiğini geçmedi.
Satırları doğrudan taramak 503 µs sürdü. İki deneme de geri alındı.
Tablodaki son sütunlar geri alma sonrası ayrı koşudandır. Değişmeyen
programlardaki oynamaları hız kazanımı saymadım.

## Dil ve kitaplık bulguları

- [C234-001](codex234_yamalar/C234-001.md) ayrılmış ad, açık P046 iletisi.
- [C234-002](codex234_yamalar/C234-002.md) döngüyü sonlandırırken T002 iletisinin sınırı.
- [C234-003](codex234_yamalar/C234-003.md) standart ağ modülünde dinleme ve kabul eksikliği.
- [C234-004](codex234_yamalar/C234-004.md) JSON kaçışında U+0000 sınırı.

Derleyici kusuru doğrulanmadı. Kolaylık açısından en çok kodu,
kalıcı metin anahtarları ve yasal hamlelerin şah denetimi gerektirdi.
Depo tek yazıcı varsayar. Günlüğün yeniden okunması ve sabit kova sayısı
büyüme sınırlarıdır. Aramada eşleşmeyen satırlar için de metin ayrılır.

## Kapanış

[Hız185 sayaç farkı ve yama önerisi](codex234_yamalar/C234-005.md)
tabandaki seçili takım hatasını 17 virgülle gösteriyor. Doğrudan istenen
kapılar geçti. Geniş takım çalıştırılmadığı için sabotaj158 yerleşim
uyarısı verdi. Statik araç bozma betiğindeki iki dinamik değiştirmeyi
aday olarak kaydediyor. [Betik](../../tests/ornek234/boz.py) her değişimin
tekil olduğunu ve çalıştırılan kopyanın doğru çıkış kodunu ayrıca sınar.
