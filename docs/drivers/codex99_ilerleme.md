# Dalga 99 · İlerleme

25 Aralık 2026, TSİ. Dal `codex/dalga99`, görev `ad87c524`, taban `5638dc5e`.
Paralel koşum eki gereği tam takımlar ve bunlara genişleyebilen seçici çalıştırılmadı.
Derlemelerde en çok iki iş, QEMU'da tek örnek kullanılır.

## A · Envanter

09.33–09.35. Derleyici ve iki konak nesnesi hazırlandı. Dalga 33 biçim sınaması
`dogrula.sh` ile geçti. [Envanter](codex99_bulgular.md) yolları ile `git ls-files`
çoklukları karşılaştırıldı. 929 satırda eksik ve yinelenen yol yok.

## B · Türkçe metin

`bc_doldur` metnin bayt sayısını alan genişliğinden düşüyordu. Konsol
`konsol_metin` içinde UTF-8'i çözüyor ve yazdırılabilir her kod noktasına bir hücre
ayırıyor. Diğer çıkarma işlemlerinde sayısal alan ve bayt ofseti kullanan yerleri
aynı gerekçeyle değiştirmedim. Güvenlik açığı araması ve tetikleyici örnek çalışması
yapılmadı. Bu inceleme H3, donanım sırası veya eşzamanlılık kanıtı sağlamıyor.

## C · B99-01

09.35–09.38. İlk tanı çıktısında yanlış yazdırma işleviyle derleme reddedildi.
Çağrıyı düzelttikten sonra, onarımdan önce `%5s` ve `İş` için doğrudan sınama
`exit=2` ve `> İş` verdi. Onarımdan sonra aynı sınama ve Dalga 33 örneği geçti.
Yeni dosyada dört sınama var. Sabotajda düzeltilmiş kopya 0, eski hesap 2 döndü.
Tekil `make -j2 calistir_chatgpt_kopru_bolum_99` 0,99 sn, atlama yok.

## D · x86_64 doğrulaması

- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_dalga33_x86 DALGA33_X86=bicim`
  78 sn, `BICIM OK`. Sayılar, tırnaklar, ikame, hata kodları ve diskteki sonuç geçti.
- Aynı QEMU düzeneğinde ikinci, geçici bir ölçümde yalnız `bicimle.elf` derlendi.
  `bicimle --metin "%5s:%-5s:\n" İş ağaç` için Python'un hesapladığı
  `'   İş:ağaç :\n'` seri çıktı, PID ve başarı koduyla eşleşti. 10 sn.
  İki koşum sıralı, ağ kapalı. Bu ek ölçüm kalıcı QEMU kâhinini değiştirmedi.

## Ek havuz · Kullanıcı programları

09.39–09.44. B99-02 için `ge_panel` ve `ge_ad` kaynaklarını konak
şablonuna aldım. İlk ölçümde küresel sayaç E010 ile reddedildi. Sayaç
yerine hücre çıktısı karşılaştırıldı. Eski sürümde altı metnin üçü yanlış,
düzeltilmiş sürümde altısı da doğru. Aynı betikteki iki sabotaj da yakalandı.

- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_dalga26_uygulama DALGA26_UYGULAMA=dosyalar`
  ile iki panelin kopyala, taşı, sil ve vazgeç adımları geçti. FAT32 denetimi 0.
- Aynı düzenekte ek QEMU ölçümü, 79 hücreye sığan 45 harflik başlık (86 bayt)
  ve 48 harflik etiket (89 bayt) için bütün kareyi karşılaştırdı.
  Başlık `/ev/` ve 41 adet ş, etiket 41 adet ç ve `.txt  3` idi.
  `PANEL99 QEMU OK`. Başlığı iki kere çözmemek için ikinci karşılaştırmayı
  kısaltma dalına aldıktan sonra iki QEMU ölçümünü de yineledim (15 ve 20 sn).

## Ek havuz · Kâhinler

417 Python dosyası sözdizimi ağacından tarandı. 10 dosyadaki 11 doğrudan
bekleme noktası ve seçilmiş hata yolları incelendi. Dört gözlem bulgularda
yer alıyor. Kâhin kaynaklarında değişiklik yok.

## Kapanış

- `git fetch origin` ve `git merge --no-edit origin/main` sonucunda taban güncel
  kaldı. Görev 99 başka birleşme dalı saymıyor. Görev dosyası `ad87c524` ile aynı.
- Kök Makefile belirli dosyaları içeriyor. Mevcut `84-birim.mk` içinden
  `99-metin.mk` yüklendi. Kök takım → `calistir_chatgpt_kopru` →
  `calistir_chatgpt_kopru_bolum_99` zinciri kayıt denetiminden geçti.
- İlk türev kontrolü yalnız `belgeler/KAPI_YUZEY_HARITASI.md` için güncelleme
  istedi. `make -j2 uretilenler_yenile` tek dosya yeniledi.
- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers --output-sync=target calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint`
  103,6 saniyede 0 döndü. 838 kapı kayıtlı, 104 gerekçeli istisna, 65 türev güncel.
  Kart, köprüdeki 321 dosya ve yeni biçim programı toplam 323 `CHATGPT_DOGRULA OK`
  satırı verdi. Panelin altı metni ayrıca karşılaştırıldı. İki sabotaj yakalandı.
  Günlükte atlama ve uyarı yok. Son konak kapısı tek başına 1,25 sn.
- `make -j2 calistir_kapi_secici calistir_tarif_tasinabilir` geçti (78 tarif dosyası).
  Tam takımlar entegrasyona kaldı. G6, AMT, harici test koşucusu ve fiziksel disk
  kullanılmadı. Tüm QEMU ölçümleri yerel x86_64 konuğunda ve sırayla yapıldı.
- 09.33–09.47 TSİ, yaklaşık 14 dk. 929 dosyanın 35'inde belirtilen konular elle
  incelendi. 894 dosyada yalnız araçla tarama yapıldı. İki işlevsel onarım,
  iki konak sınaması, iki sabotaj. C99 derleyici bulgusu yok.
