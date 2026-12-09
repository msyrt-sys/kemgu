# Dalga 27 ilerleme

Görev dosyasındaki 16 numaralı bölüm ve dört ek iş izleniyor. Başlangıç
`47dbe7b2`, çalışma dalı `codex/dalga27`. Kök Makefile yerine mevcut
`tests/drivers/Makefile.drivers` kullanılıyor.

## 1 — ext2 disk biçimi

- Süper blok geometrisi, grup tablosu, inode ve dizin kayıtları çözüldü.
- `calistir_ext2_meta` 1 KiB ve 4 KiB blok boylarında, tür alanlı ve eski
  dizin biçimlerinde C/self-host çıktısını `debugfs` ile eşledi. İki derleyici
  de bozuk süper blok imzasını reddetti.
- Sabotajda imza denetimi çıkarıldı. Bozuk imaj kabul edildi ve kapı
  `returncode=0` ile gelen yanlış dizin listesini reddetti. Geri alınınca yeşil.
- Dil kartı iki derleyiciyle yeşil. Gerçek QEMU disk yolunun kapısı bölüm 3'te.

## 2 — ext2 dosya verisi

- Doğrudan, tek ve çift dolaylı bloklar, seyrek sıfır blokları ve dosya sonu
  aralık okuması eklendi. Üçlü dolaylı blok için açık hata dönüyor.
- `calistir_ext2_buyuk` 16 MiB çıktıyı C/self-host ve `debugfs` arasında
  SHA-256 ile doğruladı. Aralık dışı çift dolaylı işaretçi iki derleyicide reddedildi.
- Sabotaj çift dolaylı tablonun hep ilk girdisini seçti. SHA-256 karşılaştırması
  kırmızı oldu. Kaynak geri alındı, kapı yeşil.
- Bölüm 1 sonrası dil kartı ve 174 testlik `calistir_chatgpt_kopru` yeşil.
