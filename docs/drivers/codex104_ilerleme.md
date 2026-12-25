# Dalga 104 ilerleme notu

25 Aralık 2026, H6 ve H7. Başlangıç 20.14, dal `codex/dalga104`. Taban `origin/codex/dalga103` (c3e01a04), görev a9c84cf8. İlk birleştirme `origin/h4/varsayilan` (6aeb7eba) ile 3bdb1e6a oldu. Görev dosyası değişmedi.

## A — Ayarlar ve kilit

- Ortak VFS kayıt doğrulaması, kullanıcıya özel dosya, tuş düzeni, kilit ve deneme sınırı. ARM ayar dizinini etkin kökte bağlıyor. GOP, x86 güç ve aygıt çağrıları desteklenmediğinde -95 dönüyor.
- `make -j2 calistir_kem_os_arm` ve ARM ayar deneyi birlikte 38 sn. x86 başlangıç nesneleri hazırlandıktan sonra aynı senaryo iki mimaride 22 sn. İkinci açılışta açık tema, US, UTC+03.00 ve sağa taşınan Ayarlar penceresi PSF hücrelerinde doğrulandı. İki sistem.cfg bayt bayt aynı.
- Geçici ARM çekirdeğinde FAT yazma aşamaları 0 ve 1 sonrasında eski, 2 ve 3 sonrasında yeni kayıt okundu. Her kesintide yeniden açılış, FSCK, dosya içeriği ve FAT sayaçları denetlendi. İlk ölçüm PL011 satır sonunda CR beklediği için durdu. Ham çıktı LF, betik düzeltildi.

- Kesinti ve sabotaj 91 sn. Temiz ELF 0 döndü. Geçersiz ekran süresi kabulünde 7, kilit kipinde 4 ve ayar yazma engelinde 9 döndü.

## Kapı seçimi

`python3 -B tools/kapi/kapi_secici.py --taban origin/codex/dalga103` sonucu `test_tumu`. Son paralel koşum talimatı gereği bu seçimi yürüten `test_secili` ve bütün toplu takımlar kapalı. Teslim takımı entegrasyonda.
