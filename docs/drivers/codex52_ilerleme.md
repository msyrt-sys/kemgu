# Codex Dalga 52 ilerleme kaydı

## 1. Kullanıcı ELF fizibilitesi

Spark'ta 73 kullanıcı programı sayıldı. Standart birleştirme yolunda
lexer'ın modül adı çakışması iki çağrıda da T024 ile durdu. Ayrı nesne
yolunda lexer ve birleşik sürücü dört kez derlendi. İki derleyici her
kaynak için aynı çözümlenmemiş sembolleri verdi. Standart birleştirme
yolu ile ayrı nesne yolu arasındaki derleme sonucu farkı, bu ölçümün
negatif denetimidir. [Sembol envanteri](dalga52_oz_barindirma.md)

## 2. x86_64 konukta `kemgu --token`

Mevcut lexer ayrı nesne olarak kullanıcı çalışma zamanına bağlandı.
`make -f tests/drivers/Makefile.drivers dalga52-token` iki QEMU koşusunda
`/ev/ornek.kem`, Türkçe tanımlayıcılı kaynak ve boş dosyanın dökümünü
konaktaki `build/codegen --token` ile bayt bayt karşılaştırdı. Eksik
dosya çıkış 1, geçersiz seçenek çıkış 2 verdi. Sekmeleri boşluğa çeviren
sarmal mutasyonu her iki derleyicide ilk karşılaştırmada reddedildi.
Lint geçti. Eski kapsam denetimine Claude'un sabit görev commit'i eklendi.
Ham kayıtlar `build/dalga52/02-*` altında.

## 3. x86_64 konukta ayrıştırma ve tip denetimi

Birleşik sürücüden yalnız çözümleme ve denetim girişleri bağlandı.
İki ELF de konak AST ve tanı dökümlerini eşledi. Geçerli kaynak,
Türkçe tanımlayıcı, kısa ondalık, sözdizimi hatası ve tip hatası
sınandı. Uzun ondalık kaynak iki ELF'te de çıkış 1 verdi. Konuk heap
üst noktası 332.240–660.320 bayt, süre bir veya iki tıktı.
[Ölçüm tablosu](dalga52_oz_barindirma.md)

## 4. Düzenleyicide F7

Kayıtlı `.kem` belgesinin ilk altı tanısı düzenleyicinin altında
gösteriliyor. Tanı satırı tıklanınca ilgili bayt sütununa gidiliyor.
İki derleyiciyle QMP piksel kâhini tip tanısını, tıklama sonrası imleci
ve geçerli kaynak için başarı durumunu doğruladı.
[QEMU ekranı](dalga52_ekranlar/04_denetle.png)
