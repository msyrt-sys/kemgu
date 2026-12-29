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

## Büyüme kapısı

Geçici IR'da işlev girişleri ve geri dalların hedefleri sayılır.
Genişlik dört katına çıkınca yeni örneklerde üst oran 4^1,3, çağrı
derinliğine dört eklenince üst oran 2. Bekleyenlerin oranı 7 altına
inerse kaydı silmek gerekir, 48 üstü başka gerileme sayılır.
Süre yalnız gözlem içindir.

| Örnek | Taban oranı | N oranı |
|---|---:|---:|
| işlev | 3,967 | 3,966 |
| çeşit | 15,806 | 4,000 |
| iç_dizi | 16,478 | 3,995 |
| çağrı | 1,570 | 1,570 |

Boş listeyle taban iki yeni gerileme verdi. Eski listeyle N iki kaydın
silinmesini istedi. Boş listeyle N geçti. On iki doğru ve hatalı örnek
ayrıca beklenen tanı satırını sınar. Kayıt calistir_surucu_konak
üzerinden kısa konak zincirine bağlıdır.

## Üretim önkoşulu

D126_01 ve yeni tanı sayfası tek başına denendiğinde yeni kapının yüzey
haritası da bayattı. Harita yenilendikten sonra izlenmeyen çalışma
kopyasında lint geçti ve 65 üretilen dosya güncel bulundu.
Bu sonuç yalnız o kopyaya ait. Asıl çalışma ağacında tanı üreticisi
değişmediği için üretilenler, seçili takım ve lint G42'de durur.
