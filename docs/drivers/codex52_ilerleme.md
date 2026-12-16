# Codex Dalga 52 ilerleme kaydı

## 1. Kullanıcı ELF fizibilitesi

Spark'ta 73 kullanıcı programı sayıldı. Standart birleştirme yolunda
lexer'ın modül adı çakışması iki çağrıda da T024 ile durdu. Ayrı nesne
yolunda lexer ve birleşik sürücü dört kez derlendi. İki derleyici her
kaynak için aynı çözümlenmemiş sembolleri verdi. Standart birleştirme
yolu ile ayrı nesne yolu arasındaki derleme sonucu farkı, bu ölçümün
negatif denetimidir. [Sembol envanteri](dalga52_oz_barindirma.md)
