# Dalga 259 · Günlük kabuk kullanımı
Aynı 40 iş ARM64'te 40/40 kaldı, x86_64'te 31/40'tan 40/40'a çıktı.
Dört hata iletisi düzeldi. x86_64 seri kabuğunda ilk 20 tuş deneyi 15'ten 20 başarıya çıktı.
En çok kullanıcı komutu çalıştıran üç aramanın toplamı ARM64'te %73,0, x86_64'te %71,8 azaldı.
ARM64 seri düzenleyicisinde geçmiş, tamamlama ve çok baytlı geri silme hâlâ eksik.

## Günlük işler

[Koşucu](../../tests/kabuk259/gunluk.py) her işi bir veya daha çok
komut ve beklenen tam yanıtla tanımlar. İlk keşifte ARM64'te 34,
x86_64'te 39 iş geçti. Bu sayılar doğrudan karşılaştırılamıyordu.
ARM64 yerleşik grep'i seçiyor, x86_64 doğrudan çalıştırmada ayrıca
PID ve çıkış kodu yazıyordu. Karşılaştırma için iki imaja da aynı
kaynaktan derlenen araçlar kuruldu. Seçenekli metin araçları
`baslat` ile ve yönlendirme veya boru içinde çağrıldı. Bu çağrılarla
ürün değişikliğinden önce dokuz iş yalnız x86_64'te takıldı.

| Sıra | İşler | Tabanda takılanlar |
|---|---|---|
| 1–4 | Arka plan işi, sonlandırma ve bekleme, 143 ve boş süreç listesi, olmayan PID | Yok |
| 5–11 | Dizin, Türkçe not, üzerine yazma koruması, kopya, taşıma, joker, silme | Yok |
| 12–16 | Çıktı, ekleme, girdi, UTF-8 bayt sayısı, sözcük sayısı | Yok |
| 17–23 | İlk ve son satırlar, numaralı ve ters arama, üçlü boru, eşleşmeme, bozuk desen | 17–23 |
| 24–27 | Bilinmeyen boru aşaması, hata dosyası, dosya ve seçenek hataları | 26 ve 27 |
| 28–36 | Değişken, iki koşul kolu, döngü, hata anında durma ve devam, ön denetim, işlev, kısa devre | Yok |
| 37–40 | Sanal kart ayarı, DNS önbelleği, geçersiz adres, TCP ayarını açma ve kapatma | Yok |

[İlk düzeltme](codex259_yamalar/C259-001.md) her boru aşamasında
program adını argümanlardan ayırdı. Ardından 26 ve 27'nin beklentileri
sıkılaştırıldı. İki mimaride de dört eski ileti reddedildi (38/40).
[Dosya ve seçenek tanıları](codex259_yamalar/C259-002.md) değişince
ikisi de 40/40 oldu. Geçersiz adet ve üst sınır iletileri korundu.

## Kırk işin dışındaki denetimler

- İki tarafta sekiz betik adımı, 15 ek arama, geçersiz program yolu,
  [kılavuzdaki arama](../../belgeler/kullanici/arm.md#dosyada-ara)
  ve durum kodları geçti. İç betik döndüğünde dış argüman korundu.
  `-e` ile hatalı ELF'ten sonraki satır çalışmadı.
- Konuk kapandıktan sonra konak FAT bilgilerini ve `gun/not.txt`,
  `liste`, `tani`, `secim`, `renk.txt` içeriklerini doğruladı.
  DNS sunucusu için ayrı yerel Unix soketlerinde gerçek Ethernet
  çerçeveleri kullanıldı. A ve NXDOMAIN yanıtlarının kimliği, sorusu,
  bayrakları, kayıt sayısı ve gövdesi bire bir karşılaştırıldı.
- Ortak seri sınama 3/3. Türkçe giriş, sondaki tek baytlık fazlalığı silme,
  Ctrl+C ve 130 durumu sınandı. x86_64 toplamı 26/26. Ctrl+R ile
  arama satırı ve eski eşleşme, Ctrl+K, oklar, geçmiş, yeniden
  çalıştırma, komut, yol ve boruda program tamamlama da denetlendi.
- [Seri farkları](codex259_yamalar/C259-003.md) ile [yerleşik araç ve
  hata akışı](codex259_yamalar/C259-004.md) ARM64 çekirdeğinde kaldı.
  Örneğin `baslat head yok259 2> err` ARM64'te ileti basıyor,
  x86_64'te dosyaya yazıyor. ARM64 seri okuyucusu kapsam dışında.
  [grep -i](codex259_yamalar/C259-005.md) iki tarafta da ASCII ile sınırlı.
  Derleyici kusuru saptanmadı.

## Ek havuz

Tek vCPU, TCG, üretim çekirdekleri ve `say115.c` ile her senaryonun
iki sınırındaki sayaç farkı alındı. Sayaç, başlangıç adresi
`[0x54200000, 0x54600000)` içinde olan kullanıcı kodu bloklarını sayar.
Boru aşamalarının tümü dahildir. Çekirdek süresi ve bekleme dahil
değildir. İlk iki ölçümde aynı üç iş en yüksek değeri verdi.
Aşağıdaki sayılar çalıştırılan konuk makine komutlarıdır.

| Mimari ve iş | İlk | 2. tur | 3. tur |
|---|---:|---:|---:|
| ARM64 19 · numaralı | 23.183 | 14.274 | 6.724 |
| ARM64 20 · ters | 23.487 | 13.235 | 5.788 |
| ARM64 21 · boru | 24.557 | 14.242 | 6.685 |
| **ARM64 toplam** | **71.227** | **41.751** | **19.197** |
| x86_64 19 · numaralı | 26.043 | 15.885 | 7.494 |
| x86_64 20 · ters | 26.415 | 14.854 | 7.127 |
| x86_64 21 · boru | 27.827 | 16.200 | 8.008 |
| **x86_64 toplam** | **80.285** | **46.939** | **22.629** |

İkinci turda düz metinler için bul aracının KMP önek tablosu
kullanıldı. Üçüncü turda bu desenler için Regex derlemesi kaldırıldı.
Baş ve son çapaları destekleniyor. Karmaşık desenler, U+FFFD ve
`-i` Regex yolunda. On desen bağımsız Python `re` sonucuyla
karşılaştırıldı. Ek sınamalar NUL, bozuk UTF-8, boş dosya, ASCII
harf duyarsızlığı ve tek başına baş çapası içeriyor.

21. işin x86_64 tekrarlarında 27.828 ve 8.009–8.010 da görüldü.
Bu küçük fark kazanç sayılmadı. 22. iş ikinci turda pahalılaştı,
üçüncü turda başlangıcın altına indi (ARM64 4.965 → 5.073 → 3.903,
x86_64 5.632 → 6.083 → 4.705). Ön sınıflandırmanın maliyeti var.
Bozuk `[` deseni 2.434 → 3.018 ve 2.748 → 3.407 komuta çıktı.
grep ELF boyutu ARM64'te 75.688 → 79.880, x86_64'te 77.368 →
81.528 bayt oldu. Tüm kabuk için hızlanma çıkarılamaz.

## Tekrar

Depo kökünde çalıştır. İlk komut iki çekirdeği hazırlar. 60 saniye
kullanıcı araçlarının hazırlanması ve iki ardışık konuğun toplam sınırı.

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kabuk259
/home/msyrt/sinirli.sh python3 -B tests/kabuk259/gunluk.py --olc --incele
```

İkinci komut sayaçları ve ortak sözleşmenin dışındaki ham seri
sonuçları da gösterir. Ölçülen üç sürüm 830581be3, b76732b4c ve
3b6f2fcc8. [İlerleme notu](../../otomasyon/chatgpt/codex259_ilerleme.md)
kapı sonuçlarını ve bilerek reddettirilen girdileri içerir.
