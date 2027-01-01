# Kitaplık bulgularının tabandaki durumu

30 Aralık 2026, h0/k120. Derleyici tanılarını küçük örneği standart girdiden
`build/kemgu --check -` ile vererek, programları Başvuru260'ın derleme ve
koşum yordamlarıyla denedim. “Ad” satırları anlam veya isim uyuşmazlığıdır.

| Kayıt | Tür | Gözlem ve karar |
|---|---|---|
| C260-001 | Hata | İki sıfırda ekok SIGABRT, ikili_ekok 0. Sıfır kuralını birleştir. |
| C260-002 | Ad | k_dene_tam hatada “eksik” yazıyor. Başvuru doğru, eski sözleşmenin “Alternatif dener” satırı yanlış. k_alternatif ile karıştırma. |
| C260-003 | Ad | [2,4] geçerli ama [1,2] ile bileşenleri farklı. Başvuru doğru. Eski “Değerler eşit mi” satırına sadeleştirme önkoşulu gerekiyor. |
| C260-004 | Eksik | Bağımlılık özetinde artık 16 satır var (f6b51aa3). Kapanmış. |
| C252-001 | Eksik | T020 yardımında artık tamam ve değer ayrımı var. Kapanmış. |
| C252-002 | Eksik | T009 yardımında artık K.sayi var. Kapanmış. |
| C252-003 | Hata | L002 ikinci imhayı kaldırmayı öneriyor. Kapanmış. |
| C252-004 | Eksik | Onarım241 Olcum.test_bozma_hedefleri geçti, utf8_ic listede. Kapanmış. |
| C234-001 | Ad | P046 uygula için başka ad öneriyor. Ayrılmış adı koru. |
| C234-002 | Eksik | T002 artık iken koşuluna yönlendiriyor. Kapanmış. |
| C234-003 | Eksik | dinle içe aktarılamıyor (T002). İstemci sınırını açıkla. Dinleyici için çalışma zamanı gerekiyor. |
| C234-004 | Eksik | JSON okuyucusu U+0000 taşıyamıyor. Hata metnini koru, sınırı başvuruya ve sınamaya ekle. |
| C234-005 | Hata | Hız185 metin geçti. 4142 çıktı, yükle 624, seç 116, eşit 522. Kapanmış. |
| [C266-001](codex266_yamalar/C266-001.md) | Hata | Sonraki sıfırın sıfırlayacağı ara EKOK taşıyor. |
| [C266-002](codex266_yamalar/C266-002.md) | Hata | Dizi OBEB'inde sonuç sığsa bile ilk mutlak değer taşabiliyor. |

Eski sözleşmenin iki elle yazılmış satırı `tools/belge/sozlesme.tsv` içinde,
bu dalganın dışında. Önerilen metinler C260-002 ve C260-003 kayıtlarında.
