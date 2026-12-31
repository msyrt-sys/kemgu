# Dalga 278 · Yalnız klavyeyle kullanım

- ARM64 QEMU'da fare aygıtı olmadan altı iş grubu geçti.
- Menüye eklenebilen 15 pencere türünde küçültme ve kapatma odağı doğrulandı.
- Türkçe F'de ğ artık güç sorusunu onaylamıyor. H soruyu kapatıyor.
- 13 işlemde konuk komut sayısı %94,5 azaldı. 13 kare tam çizimle aynı.
- x86_64 üretim ELF'i 4.248 bayt büyüdü. 6.000 bayt sınırında 1.752 bayt kaldı.

## Önce

[Uygulama, panel ve kutu dökümü](codex278_erisim.md) görev commit'i
9f1d15994 üzerinden çıkarıldı. Pencere taşımak ve boyutlandırmak zaten
mümkündü. Başlık döngüsü uygulamaya bağlıydı. Tarayıcıda yatay oklar
geçmişe gidiyordu. Simge sürüklemek, başlığa çift tıklamak ve alan
seçmek için işaretçi gerekiyordu. Sıfırlama sorusunda iki düğmenin
altındaki örnekler aynı rengi verdi (0x223042).

## Sonra

1. Envanterde klavye ile erişilebilen öğeler ve eksikler ayrı gösterildi.
2. Alt+Insert işaretçiyi açar. Oklar 16, Shift ile 1, Ctrl ile 64 piksel
   ilerler. Boşluk sol, Enter sağ, Home orta düğme işlevi görür.
   PgUp ve PgDn tekerleği çevirir. Beyaz alt çizgi onay seçimini gösterir.
   Tab, Shift+Tab ve yatay oklar seçimi değiştirir. Enter seçimi uygular.
   Sınamada iptal sonrasında 750 ms korundu, onayda 500 ms geri geldi.
3. Alt+Boşluk başlığa geçer. Tab ve ters Tab beyaz çerçeveyi taşır.
   Esc içeriğe döner. Üç terminalle taşıma, boyutlama, ters geçiş,
   küçültme, geri getirme ve kapatma denendi. Okuyucu ve tarayıcıda
   başlık odağıyla Alt+Sağ pencereyi 8 piksel taşıdı.
4. Dosyalar F1 listesini dizin, USB ve çöp durumuna göre verir.
   Ayarlar'da F1 ağ sekmesine ayrılmıştır. Terminalin işlev tuşları
   korunur. Super+F1 yardımına ve [masaüstü kılavuzuna](../../belgeler/kullanici/masa_turu.md)
   yeni yollar eklendi. Super+Shift+F12 ve klavye ile sürükleme
   sonucunda FAT üzerindeki PNG açılıp 65 × 17 RGB olarak doğrulandı.
5. Türkçe Q ve F'de Ctrl+S aynı kaydetme istemini açtı. Gerçek
   virtio tuşlarıyla F düzeninde Alt+A, kirli belge E/H ve güç
   sorusunda ğ ile H sınandı. Araç çubuğunun ürettiği mantıksal
   tuşlara ikinci bir düzen çevirisi uygulanmıyor.
6. `calistir_klavye278` üretim ELF'ini 1280 × 800 kurulu konukta
   çalıştırır. Tek vCPU, TCG ve boş QMP `query-mice` listesi zorunlu.
   Altı grup, 13 RGB denetimi, hücre metinleri, süreç çıkışı ve FAT
   doğrulaması var. Konuk denetiminin zaman sınırı 60 saniye.

## Ek havuz ve ölçüm

İlk turda klavye işlevleri hazırdı. Henüz başlık ve kutu için tüm
pencere çiziliyordu. İkinci turda en pahalı işler soru, Sol ve Tab
oldu. Kutuyu açarken yalnız ilgili alanı, seçim değişince iki alt
çizgiyi yeniledik. Üçüncü turda ileri, geri ve başlık odağı öne çıktı.
Bu kez iki başlık düğmesinin alanını yeniledik. İçerik değişirse
pencerenin eski çizim yolu çalışır.

Aşağıdaki sayılar 0f1bce13e, 10d29525f ve 04d1b3dc1 sürümlerinin
aynı başlangıç karesiyle yeniden ölçümüdür. Dalga 261 bekleme
noktasında olay verildi. Ayarlar açılışı ve ilk çizim ölçümden
önce tamamlandı. Dalga 207 eklentisi TCG'de iki işaret arasındaki
konuk komutlarını saydı. Birer kez uygulanan 13 iş toplandı.
%3 altı farklar kazanç sayılmadı. Bu deney tüm masaüstü için bir
hız oranı vermez.

| İş | Tur 1 | Tur 2 | Tur 3 | Azalma |
|---|---:|---:|---:|---:|
| baslik | 5.563.181 | 5.563.181 | 234.929 | %95,8 |
| ileri | 5.565.756 | 5.565.756 | 238.097 | %95,7 |
| geri | 5.565.752 | 5.565.752 | 238.093 | %95,7 |
| don | 5.535.140 | 5.535.140 | 211.922 | %96,2 |
| isaret | 91.623 | 91.623 | 91.631 | — |
| hizli | 21.788 | 21.788 | 21.799 | — |
| ince | 21.884 | 21.884 | 21.895 | — |
| birak | 91.589 | 91.589 | 91.597 | — |
| soru | 6.072.207 | 1.539.860 | 1.539.871 | %74,6 |
| vazgec | 5.846.265 | 37.064 | 37.069 | %99,4 |
| sag | 5.846.045 | 37.065 | 37.070 | %99,4 |
| sol | 5.846.269 | 37.068 | 37.072 | %99,4 |
| ters | 5.846.047 | 37.067 | 37.072 | %99,4 |
| Toplam | 51.913.546 | 24.144.837 | 2.838.117 | %94,5 |

İlk kısmi çizim denemesinde tam kareyle 12/13 eşleşme vardı.
[C278-002](codex278_yamalar/C278-002.md) düzeltmesiyle her adımda
3.072.000 RGB baytı eşleşti. Tek satır eksiltilen iki hasar alanı
dört başlık ve dört düğme karesinde fark verdi. Bozuk konukta
mantıksal seçimler hâlâ doğruydu.

## Sağlamlık ve tekrar

- Virtio tablet eklenince kapı QMP listesindeki aygıtı reddetti.
- Geçici konukta ters sekme, iki hareket adımı, Sol, harf eşlemesi,
  menü yönü ve F12 karşılığı bozuldu. Asıl konuk 16/16 geçti. Bozuk konukta geri,
  hızlı, ince, sol, ters, harf, menü ve kesit reddedildi. Derleme hatası veya
  zaman aşımı bozma başarısı sayılmadı.
- Üretim ELF boyları x86_64 için 1.565.104 → 1.569.352, ARM64 için
  1.374.808 → 1.375.088 bayt. Birden çok uygulamadaki aynı oturum
  yazımı ve tam çizim tek yerde toplandı. Ölçüm konuğunun boyu bu
  hesaba katılmadı.

Depo kökünde, ARM64 çekirdeği ve derleyici hazırken aşağıdaki
komutlar ayrı ayrı çalışır. Geçici FAT ve ELF dosyaları `build/`
altında tutulur.

```sh
export KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_klavye278
/home/msyrt/sinirli.sh python3 -B tests/klavye278/uygulamalar.py
/home/msyrt/sinirli.sh python3 -B tests/klavye278/olcum.py
/home/msyrt/sinirli.sh python3 -B tests/klavye278/kare.py
/home/msyrt/sinirli.sh python3 -B tests/klavye278/boz.py
```

## Kalanlar

- [C278-001](codex278_yamalar/C278-001.md) güç sorusundaki yanlış
  onayı kaydeder. Gerçek güç düğmesi veya fiziksel donanım denenmedi.
- [C278-003](codex278_yamalar/C278-003.md) ARM64 virtio PrintScreen
  kaybını kaydeder. Çekirdek eşlemesi kapsam dışı kaldı. Super+F12
  aynı masaüstü komutuna ulaşır.
- Menü dışı araçlar ve bazı sürükleme hedefleri için kanıt kaynak
  incelemesi ve ortak olay yoludur. Her uygulamanın her işlemi
  ayrı bir uçtan uca sınamadan geçirilmedi. Yeni faresiz kapı ARM64
  üzerindedir. x86_64 için mevcut masaüstü ve ayar sınamaları kullanıldı.
- [Koşum kaydı](../../otomasyon/chatgpt/codex278_ilerleme.md) hedefleri,
  süreleri ve tekrarları içerir. Paralel koşum gereği tam, geniş ve
  dayanıklılık takımları çalıştırılmadı.
