# Dalga 274 · Ayarların kalıcılığı

- %125 seçimi ARM64 ve x86_64'te yeniden açıldıktan sonra korundu. Eski okuyucu aynı kaydı %200 gördü.
- Sekiz QEMU açılışında eski kayıt, yeni kayıt, sıfırlama ve bozuk kayıt sınandı.
- Ayarlar'da Del onay ister. Esc vazgeçer, Enter varsayılanları yükler.
- On iki tuşun işlenmesi iki ek turda 113.514 komuttan 51.855'e indi (%54,32).
- x86_64 üretim ELF'i 4.184 bayt büyüdü. 8.000 baytlık bütçeden 3.816 bayt kaldı.

## Önce ve sonra

[Kayıt listesi](codex274_ayarlar.md) yazma anını ve açılışta okuyan
işlevleri gösterir. Taban görev commit'i `3ab0a7f5b`. Üretim boyutları
`tests/masa231/boyut.py` ile ölçüldü.

| Bulgu | Önce | Sonra |
|---|---|---|
| [C274-001](codex274_yamalar/C274-001.md) | F10 ile %125 yalnız oturumda | Sonraki ayar yazımından ve yeniden başlatmadan sonra da %125 |
| [C274-002](codex274_yamalar/C274-002.md) | Hesap klavyesi F11 seçimini siliyordu | Kişisel US klavye ve otomatik tema birlikte okunuyor |
| [C274-003](codex274_yamalar/C274-003.md) | Tek bozuk satır tüm dosyayı sessizce düşürüyordu | Masaüstüne ulaşan geçerli komşular korunuyor, oturum başına bir uyarı |
| [C274-004](codex274_yamalar/C274-004.md) | Büyük ekranda açık %100 kayboluyordu | Kayıtlı %100 ile otomatik seçim ayrılıyor |
| ARM64 ELF | 1.370.056 bayt | 1.378.392 bayt |
| x86_64 ELF | 1.560.632 bayt | 1.564.816 bayt, 1.572.864 sınırına 8.048 bayt |

## Doğrulama

`make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_ayar274`
hazır ARM çekirdeğiyle 41,57 saniyede geçti. 60 saniye sınırı Python
tarifine aittir. Başlangıçtaki çekirdek hazırlığı bu sürenin dışındadır.

1. **YAZ** aşaması CRLF, LF'siz son satır ve iki baytlık eski görünümle
   başlar. Açılıştan sonra olay döngüsünün yerine geçen tuş dizisi gerçek
   ayar işleyicilerini çağırır. Konak, FAT ve kayıt baytlarını bağımsız
   denetler. ARM64 yönetici hesabında kişisel, PC hesapsız kurulumda ortak
   tercih yolunu kullanır.
2. **OKU** aynı diskle yeniden başlar. Tema, klavye, yazı, yumuşatma,
   efektler, duvar seçimi, parlaklık, süre, saat dilimi, tuş tekrarı,
   güç, ölçek, ekran kipi, IPv4 ve iki DNS, oturum seçimi, ses ve üç
   kısayol denetlenir. Ağ aygıtı yoktur. IP değerleri dosya verisidir.
   Değişmemiş `ayar_coz` ile eski okuyucunun sonucu da sınanır.
   Sıfırlama iptal edilir, sonra onaylanır. Konak dosyaları tekrar okur.
3. **SIFIR** üçüncü açılışta varsayılanları, korunan ağ, kip ve oturum
   seçimini, büyük ekran bayrağıyla açık %100'ü doğrular.
4. **BOZUK** ayrı veri içeriğiyle bilinmeyen, yinelenen ve aralık dışı
   alanları, NUL'u, kısa kayıtları ve iki bildirim turunu sınar. PC'de
   çekirdeğin seri uyarısı bir kez çıkar ve yedek ilk dosyayla aynıdır.

Ek denetimler `/home/msyrt/sinirli.sh python3 -B tests/ayar274/klavye.py`
ve `/home/msyrt/sinirli.sh python3 -B tests/ayar274/boz.py` ile çalışır.
İlki üretim ARM64 ELF'ine virtio klavye girdisi verir. PSF hücrelerinde
500 → 750 → 750 → 500 ms ve iki onay başlığı, FAT'ta %125 kaydı aranır.
İkincisi geçici konuk kaynağını bozar. Beklenen ret adları ve aşamaları
birebir karşılaştırılır. Son koşum 13 bozmada 17 beklenen ret verdi.

Üretim x86_64 ELF'i ayrıca Dalga 43'ün ağ kartı olmayan
`ayar-efi-d49` ve `gop` senaryolarından geçti. F12 ile geçersiz giriş
reddedildi, NTP tercihi yeniden açılışta korundu. Altı ekran kipi,
önizlemeden dönüş, iptal ve kayıtlı çözünürlük sınandı.

## Ek havuz

`/home/msyrt/sinirli.sh python3 -B tests/ayar274/ayar.py arm` ile tek
vCPU üzerinde TCG eklentisi kullanıldı. Her iki saat okuması arasında
yalnız masaüstü ELF'inde `masa_ayar_tus` ve çağırdığı işlevlerin
komutları sayıldı. Çizim, çekirdek ve disk bekleme süresi ölçüme girmez.
İlk tur kalıcılık ve sıfırlama tamamlandıktan sonraki sürümdür.

| İşlem | 1 · 0b724764e | 2 · 7075d55f3 | 3 · 223cdad1a |
|---|---:|---:|---:|
| F2 yazı | 296 | 296 | 296 |
| F3 tema | 106 | 106 | 106 |
| F4 efekt | 297 | 297 | 297 |
| F5 parlaklık | 193 | 193 | 193 |
| F6 süre | 181 | 181 | 181 |
| F7 gecikme | 17.465 | 12.455 | 9.462 |
| F8 hız | 18.646 | 12.756 | 9.222 |
| F9 yumuşatma | 251 | 251 | 251 |
| F10 %150 | 16.820 | 10.133 | 6.103 |
| F10 %200 | 16.824 | 10.137 | 6.107 |
| F10 %125 | 18.515 | 11.828 | 7.798 |
| F11 otomatik tema | 23.920 | 16.403 | 11.839 |
| Toplam | 113.514 | 75.036 | 51.855 |

İkinci turda en pahalı üç işlem F11, F8 ve %125 idi. Her satırın
uzunluğunu bir kez almak toplamı %33,90 azalttı. Sonraki üçlü F11,
F8 ve F7 oldu. Aynı bayt kopyalama döngüsünü bütün sistem ayarlarına
uygulamak toplamı bir %30,89 daha azalttı. Her turda aynı kayıtlar
ve açılış sonuçları arandı.

## Kalanlar

- Ortak v1 çözücüsü kapsam dışında ve doğrudan 125 değerini reddediyor.
  Bu nedenle %125 kaydı iki satırdan oluşuyor. Eski yazıcı veya kabuk
  dosyayı yeniden kurarsa yorum ve açık %100 kaybolabilir. Çekirdek
  yazımı ile ek satırın yazımı tek atomik işlem değildir.
- PC çekirdeği bozuk ortak dosyayı masaüstünden önce değiştirebilir.
  Özgün satırlar `/ayarlar/ayar0.bak` içinde kalır. Yalnız bu dosya
  bozuksa kullanıcıya çekirdek bildirir. Masaüstü ayrıca kendi gördüğü
  bozuk kayıtlar için bir bildirim çıkarır.
- Del, [kılavuzdaki](../../belgeler/kullanici/masa_turu.md) masaüstü
  tercihlerini sıfırlar. Birden fazla dosya yazılır. Sonraki yazım
  başarısız olursa önceki başarılı yazımlar geri alınmaz.
- ARM64'te ESP için 105/5 çağrısı `-95` döndürüyor. Kapsam dışındaki
  platform kodu değiştirilmedi. Fiziksel donanım ve ağ bağlantısı sınanmadı.
