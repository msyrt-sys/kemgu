# D · Taban kapılarının yeniden ölçümü

- calistir_std113 iki make dosyasıyla geçti. 62 dosya örneği, 10100 sayı,
  günlük 4, şablon 13. Dalga 124'teki altı C hatası bu tabanda yok.
  bc708d86 eski oner işlevinin C tanımlarını yeniden eklemesini kaldırdı.
  tools/derleme/sayi113.py:14–23 artık altı koşulu sayıp geçici kopyada
  yavaş yolları zorluyor. Eski araç için tek satırlık öneri, eski modülü
  bu onarılmış sürümle değiştirmek. Güncel kodda düzeltilecek satır yok.
- calistir_uretilenler bu kez tools/belge/tani_dizini.py:12–21 içinde
  hata verdi. D-1289 sonrasında tani_metni iki basamaklı G42 de içeriyor.
  Diğer kodların biçimini genişletmeden G42'yi ekleyen D126_01.patch
  yalnız öneridir. Üreticinin envanter girdileriyle build/oneri/tani
  altında denendi. belgeler/kitap/tani-dizini.md tek yeni G42 satırı
  aldı. Asıl araç ve kitap kapsam dışı. Eski 394 dosya engeli görünmedi.
