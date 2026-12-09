# Dalga 25 bulguları

## C25-001 — Yalnız desende bulunan metin sabiti

C derleyicisi bir metin sabiti yalnız `eşleş` deseni içinde kullanıldığında
LLVM üretimini durduruyor. Self-host LLVM üretiyor. Ölçülen iki komut
`build/kemgu --llvm build/dalga25-probe/metin_esles.kem` ve
`build/codegen --llvm build/dalga25-probe/metin_esles.kem`.

```kemgu
işlev main() -> tam32 {
    değişken kip: metin = "1024x768";
    eşleş kip {
        "800x600" => { ver 0; }
        _ => { ver 1; }
    }
}
```

C rc=1 ve `metin literal kayitsiz`. Self-host rc=0 ve 6772 bayt LLVM.
Ekran kipi komutu mevcut `bm_esit` karşılaştırmasını kullanıyor.

## Çevre ve kalan kapsam

- Bölüm 4 ve 6. Konakta `mcopy` ve `mdir` yok. Gerçek QEMU diskleri
  Python FAT okuyucusu ve `fsck.fat` ile doğrulandı.
- Bölüm 8. Dikey USB tekerleği QEMU GOP kareleriyle doğrulandı. Yatay HID
  kaydırma için aygıt raporu işleme ve kullanıcı arabirimi desteği açık.
- Bölüm 11. UEFI devir alanı etkin GOP kipini taşıyor. QEMU standart
  VGA BGA üzerinden canlı kip değişiyor. Firmware GOP kip tablosunun
  çekirdeğe aktarımı açık.
- Bölüm 15. QMP ile ARM KVM'nin dört vCPU'sunda dört eşzamanlı EL0
  bağlamı, iki derleyicide ayrı ayrı doğrulandı. Seri kabuğun
  deneysel SMP süreç zamanlayıcısı ile `top` bütünleşmesi açık.
- Bölüm 16. ARM virtio-mmio ağ envanteri seri kabukta yer alıyor.
  ARM USB envanteri ve seri kabuktan x86 ile ortak aktarım komutu açık.
- Başarım. Bölüm 1–3 ölçüm tabloları ilerleme dosyasında. Host yükü ve QMP
  tuş gecikmesi özellikle milisaniyelik kabuk ölçümlerine yansıyor.

## Açılış ölçümü

Beş eşli self-host ölçümünde konak medyanı 1190,6 → 1410,2 ms,
konuk medyanı 876,2 → 992,4 ms. Koşumlar eşzamanlı tam takım yükü
altında 40–45 konak işiyle ölçüldü. Tam takımlardan sonra çekişme
görülmeyen altı eşli, dönüşümlü self-host ölçümünde konak medyanı
566,7 → 570,0 ms ve konuk medyanı 460,9 → 459,0 ms oldu. Seri
açılış işareti ilk konsol karesi çizilmeden önce çıkıyor. Bu
ölçümde açılış medyanı hedefi doğrulanmadı.

## Ara tam takımlar

| Kontrol noktası | Duvar süresi | Kapı | Kırmızı | Çıkış |
|---|---:|---:|---:|---:|
| Bölüm 5 | 36 dk 37 sn | 221 | 9 | 2 |
| Bölüm 10 | 35 dk 44 sn | 221 | 11 | 2 |
| Bölüm 15 | 32 dk 49 sn | 241 | 5 | 2 |

- Bölüm 5 ve 10 için çalışma ağaçlarını derin bir yola kurdum. QMP ve
  qtest yolları 107 baytlık Unix soket sınırını aştı. Bölüm 10'da
  ekran geçmişinin 800×600 QMP kare karşılaştırması da kırmızı verdi.
- Bölüm 15 kısa yollu ağaçta koştu. ARM zaman oranı, ARM SMP ve
  ARM SMP kilit kapıları ile x86 SMP bellek stresi üst üste binen
  takımlar sırasında ölçüm veya bekleme sınırına ulaştı.
- Bölüm 15'in aktarım kâhini kullanım hatasını beklerken hata
  metnini yasaklayan yardımcısını çağırıyordu. Bölüm 18'de doğru
  seri karşılaştırma kullanıldı. Düzeltilen iki konuk kapısı iki
  derleyicide geçti.

## Son koşum öncesi düzeltmeler

- Renklendirme birim testi `program15` altına alındı. Kökteki
  `test/kapi_haritasi.tsv` içeriği aynı kaldı, yüzey belgesi
  güncellendi. Yüzey, seçici ve renk birim denetimleri geçti.
- `bul` komutunun argümansız kullanım metni boru hattında
  işleniyor. Son koşumda iki derleyicide çıktı değişikliği
  yakalandı, var olan metin korundu. Düzeltilen boru hattı ve
  `--sinir` kapıları C ve self-host ile geçti.

## Son iki ardışık tam takım

İki koşum `159138a9` üzerinden, kısa çalışma ağacında, yalnız
loopback açık bir ağ ad alanında ve `make -k -j10 --output-sync=target
test_tumu_olcum` ile yapıldı. Her koşum öncesi geçici yapım dizinleri
temizlendi.

| Koşum | Duvar süresi | Ölçülen kapı | Kırmızı | Yeni geçici dizin | Çıkış |
|---|---:|---:|---:|---:|---:|
| 1 | 18 dk 43 sn | 240 | 0 | 0 | 0 |
| 2 | 18 dk 28 sn | 240 | 0 | 0 | 0 |

- Her iki koşumda TCP kayıp/sıra ve toplu ACK, x86–ARM SHA-256,
  C/self-host x86 GOP kareleri, ARM SMP ve x86 SMP bellek kapıları geçti.
- Açılış kapısının 650 ms konak eşiği iki koşumda da geçildi.
  C medyanları 481,4 ve 454,7 ms. Self-host medyanları 587,3 ve
  558,1 ms. Bunlar mevcut eşik denetimidir.
- Kök `lint` hedefi bulunmadı. `calistir_sifir_uyari` denetimi
  40 dosyada sıfır GCC uyarısı verdi. T045 taraması 879 dosyada
  sıfır alan erişimi ihlali verdi.

## Tekil tekrarlar

Ara takımın aralıklı kapıları son kod üzerinden, tam takımların
ardından birer hedef halinde üçer kez çalıştırıldı.

| Kapı | Geçen tur |
|---|---:|
| `calistir_arm_smp` | 3/3 |
| `calistir_arm_smp_kilit` | 3/3 |
| `calistir_arm_zaman_orani` | 3/3 |
| `calistir_bm_x86_smp_bellek` | 3/3 |
| `calistir_x86_erken_gop` | 3/3 |

Kısa yollu son iki tam takım, ilk iki ara takımda soket
uzunluğuna takılan QMP ve qtest kapılarını da geçti.
