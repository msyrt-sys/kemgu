# Dalga 94 · Bulgular

## H2 · C94 kayıtları ve sınırlar

Açılmış C94 kusuru yok. `codex94_dil.md` içindeki P046 ve T045 dilin
öngördüğü retler. `stdlib/ag` yalnız bağlantı açıyor. Dinleyici
`tests/programlar/dinle.py` içinde, 127.0.0.1 ve işletim sisteminin
seçtiği geçici port ile sınırlı. Testler geçici bir çalışma dizininde
küçük metin dosyaları kullanıyor. Uzun koşu bellek sonuçları
[ilerleme notunda](codex94_ilerleme.md).

## H2 · Beş hesap yolu

`python3 -B tests/programlar/basarim.py` ile bu aarch64 makinede
25 Aralık 04.29 TSİ. Clang -O2, KEMGU düz kip, runtime ayrıca -O2.
Önce tam standart çıktı karşılaştırıldı. Ardından her çiftin sırası
dönüşümlü değişti. Yedi koşumun süre ve tepe RSS ortancaları.
Süre duvar saati, süreç başlatma ve /usr/bin/time dahil, çıktı /dev/null.
Oran payında KEMGU var. Makine paylaşımlı, bu sonuçlar eşik testi değil.

| İş | KEMGU ms | C ms | Süre oranı | KEMGU KiB | C KiB | RSS oranı |
|---|---:|---:|---:|---:|---:|---:|
| Desen | 114,283 | 8,039 | 14,22 | 1624 | 1264 | 1,28 |
| Fark | 57,804 | 15,747 | 3,67 | 28344 | 5072 | 5,59 |
| Sıkıştırma | 68,607 | 31,913 | 2,15 | 3408 | 1072 | 3,18 |
| Zamanlayıcı | 66,828 | 31,716 | 2,11 | 6296 | 3344 | 1,88 |
| Işın | 63,874 | 113,971 | 0,56 | 6616 | 1264 | 5,23 |

C kopyaları yalnız ölçülen girdi biçimlerini işler. 1,5 üzerindeki
dört KEMGU ikilisinde ayrıca `perf record -e cpu-clock:u` ve
`perf report --stdio --no-children` kullanıldı. Yüzdeler tek profildeki
örneklerin payı. Kaynakla bağlantılar olası maliyetleri gösteriyor.

- Desende 360 atom × 12.000 bayt. `tara` %53,38, `__strlen_asimd`
  %26,32. Önek tablosunda atomlar yapı olarak okunuyor. Dış döngü
  boyu tekrar soruyor, `bayt` da uzunluk denetimi yapıyor.
- Farkta 1.000 × 1.000 satır. `kdl_dizi_al_tam` %28,12,
  `kdl_dizi_ekle_tam` ve `kdl_metin_esit` %21,88’er. Matris her
  hücreyi ekleyerek büyüyor. Sonuç da her satırda yeniden birleştiriliyor.
- Sıkıştırmada 48.000 bayt. `kdl_dizi_al_tam` %58,09, `paketle`
  %36,10. Her LZ adayı için iki denetimli dizi okuması yapılıyor.
  C aynı 255 baytlık pencerede doğrudan indisliyor.
- Zamanlayıcıda 100.000 iş. Öbekten alma %41,86, ekleme ve
  `__memcpy_sve` %16,28’er, `kdl_dizi_al_yapi` %14,53. Her karşılaştırmada
  ve aşağı kaydırmada dört alanlı iş taşınıyor.
- Işın için 400 × 400, iki iş parçacığı, 64 öğeli kanal. C koşul
  değişkeni kullanıyor ve satırları anında yazıyor. KEMGU PPM’yi
  bellekte kuruyor. Kanal ve çıktı stratejileri oranı etkiliyor.

## 1.0 sonrası

Ek ölçüt önerilmedi.
