# Dalga 156 · 1.0 kanıt envanteri

29 Aralık 2026, taban 40901f73. [Hedef](../../belgeler/KEMGU_1.0_Hedefi.md)
ile [ölçütler](../../tools/kabul/olcut.tsv) karşılaştırıldı. Dalga 155'in
kayıtlı raporunda 58 maddenin 15'inde kapı alanı boştu. Aşağıdaki
kısa kapı adları `calistir_` önekiyle okunur.

| Madde | Onaylanan sınama | Önceki boşluk | Kullanılabilecek kanıt |
|---|---|---|---|
| H0.1 | Kabuk LLVM CPU süresi C'yi aşmaz. | Süre tohuma göreydi. | derleme_olcum, C-son için aynı girdi ve işlemci |
| H0.2 | LLVM tepe RSS en çok C'nin 1,25 katıdır. | Mutlak KiB tavanı oran vermiyordu. | derleme_olcum ve C-son RSS |
| H0.3 | Denetim CPU süresi Spark'ta C'yi, paylaşılan koşucuda 1,25 katını aşmaz. | Tohumun iki tavanı başka. | derleme_olcum ve o türün C-son süresi |
| H0.4 | Denetim RSS en çok C'nin 1,25 katıdır. | Tohum C yerine geçemez. | derleme_olcum ve C-son RSS |
| H0.6 | Dört oranın her aşımı kapıyı düşürür. | Yalnız tohum ve ölçek zorlanıyor. | derleme_olcum, dört sınırın ayrı bozumu |
| H1.6 | Tüm takımlar tek derleyiciyle ve G6 ile geçer. | Tek bir komut bunu göstermiyor. | Make grafı, takım günlükleri ve aynı sürümün fiziksel kaydı |
| H1.11 | Son C kaynağı c-kahin-son etiketinde kalır. | Yerel etiket yayın kanıtı sayılmaz. | Yayın sorumlusunun etiket ve hedef commit kaydı |
| H1.12 | Kabuk LLVM süresi C-son'un iki katını aşmaz. | Tohum oranından çıkarılamaz. | H0.1'in ham ölçümü, ayrı eşik |
| H1.14 | Windows ve Linux tohumdan kurulur ve CI geçer. | Yerel prova iki CI işi yerine geçemez. | Aynı commit için iki CI işinin kimliği ve sonucu |
| H2.3 | Kaynak uyumu kesinleşir ve açık kararlar 1.0'dan ayrılır. | Örnekler dil sahibinin onayını ölçmüyor. | dil_tanimi, uyumluluk metinleri, karar tablosu ve açık G kayıtları |
| H3.2 | Her garantinin karşı örneği, sabotajı ve geçerli komşusu vardır. | Toplam program sayısı bağları göstermiyor. | Dil kuralı, garanti ve inceleme satırları, satır başına bozma |
| H3.3 | Açık sessiz yanlış kalmaz. | Tek korpusun sıfırı öteki kayıtları kapsamıyor. | garanti, inceleme ve LOOP'un yalnız Sırada bölümü |
| H4.4 | Hız ilkesi D-780 ile uyumludur. | Bellek ölçümü ilkenin metnini sınamıyor. | CLAUDE.md Hız maddesinde bölge, tahliye ve iki hedefin varsayılanları |
| H5.11 | Her main birleşmesi otomatik G6 kapısından geçer. | Sanal açılış ve tek elle deney diziyi kanıtlamaz. | Birleşme aralığı ve her birleşmenin otomatik fiziksel koşu satırı |
| H8.3 | G6 kılavuzunun PXE ve USB yolları günceldir. | Sanal kurulum fiziksel adımları doğrulamaz. | Aynı kılavuz ve imajla iki fiziksel açılış kaydı |

