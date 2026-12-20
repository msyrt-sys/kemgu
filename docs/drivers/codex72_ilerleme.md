# Dalga 72 · KEMGU editör desteği

Başlangıç 20 Aralık 2026 08.12 TRT, `5464233d` (Dalga 69 üstü).
Hazırlıkta mevcut lexer farkı 22/22. Kök Makefile değişikliği seçicide
zorunlu tam takıma gittiğinden kayıt ayrı hazırlık commit'inde (`e2cd522d`).
Tam takım seçimi çalıştırılmadı. Editör, seçici, kapsam yüzeyi, kayıt,
paylaşım ve bütçe denetimleri geçti. Aşağıdaki her bölüm kendi kapısından
sonra commit edildi ve `make test_secili TABAN=…` ile sınandı.

1. **Sözcükler.** C'nin bitişik UTF-8 dizgileri, parser ve tip tablosu ile
   `--token` ölçümleri 46 anahtar, 25 tip adı (örtüşenler var), 38 simge
   verdi. `CLAUDE.md` listesindeki 34 + 7'ye ek beş ad genel, küresel,
   çeşit, çıplak ve satıriçi_asm. `@` ve tek `#` hatalı. Ters eğik çizgi,
   sözcük sınırı taranırken sonraki baytı tüketiyor. Bunun çalışma anında
   bir kaçış dönüşümü yaptığı varsayılmadı. Bayat anahtar mutasyonu reddedildi.
2. **TextMate.** Üretilen gramer bildirim ve çağrı adlarını, yolları, iç içe
   yorumları ve değişken sayıda # içeren ham dizgileri ayırıyor. Geçersiz
   kapsam adı mutasyonu rc=2, geri yükleme sonrası 5 test geçti.
3. **Belirteçleyici.** 2.108 izlenen dosyada 2.062.301 geçerli belirteç ve
   yorum, 0 fark, muafiyet yok. C'nin HATALI baytları ayrı, geçerli
   belirteçlere katılmıyor. Güncel C/self dökümleri birebir eşit.
   `eğer` silinince test_soz, özyineleme kaldırılınca test_sekiller rc=1.
   Geri yükleme sonrası 9 test, yüzey ve T045 geçti. Eski aracın bağımsız
   deneyi C72-001'de.
4. **VS Code.** Paket ve yapılandırma alanları, beş parçacığın varsayılan
   kodu, gerçek stdio LSP aç/değiştir/kapat akışı geçti. Paket uzantısı
   .xyz yapılınca rc=1. Editör 12 test, mevcut LSP 26/26. GJS üzerinde
   sahte VS Code API'siyle tek baytlık parçalardan Türkçe tanı ve yedi
   giden ileti doğrulandı. Gerçek VS Code, Node, Oniguruma çalıştırılmadı.
   Lisans kararı açık.
5. **Vim.** Gerçek Vim 9.1 dosya türü, iç içe yorum, ham dizgi, sözcük,
   olumsuz önek, tip ve sayı denetimleri geçti. işlev silinince rc=1.
   13 Python testi geçti. Sublime aktarım tarifi eklendi. Kullanıcının
   son talimatı uyarınca ara takım 10. bölüm sonuna alındı.
6. **Linguist.** Dört küçük örnek C ve self --check ile geçti. Yanlış tm_scope
   rc=1. Üretilen yüzey, T045 ve 15 editör testi geçti. Renk ve uzantı
   çakışması ile başvuru eşiği çevrimdışı teyit edilemedi. Başvuru yok.
7. **Yerel istatistik.** a44eba0c8552 için 18.057.088 kaynak baytının
   %51,17'si KEMGU. JSON ve tablonun ilk üç satırı eşit. .kem → C
   mutasyonunda iki test reddetti (rc=1). Editör kapısında 17 test geçti.
   README ve .gitattributes değişmedi.
8. **Teslim hazırlığı.** İlk lint Makefile ve CODEX_GOREV_72.md için
   eski kayıt listesinden döndü. Görev dosyası 5464233d ile sabitlendi,
   Dalga 69 tabanı ve 72'nin dokunmayacağı alanlar ayrıldı. 12 sentetik
   yasak değişiklik reddedildi, Makefile kabul edildi. Alt Makefile ile
   lint geçti. Birleşim ve teslim adımları aşağıda.

## Bölüm kapıları

| Bölüm | TABAN | Seçilen kapı | rc |
|---|---|---:|---:|
| 1 | e2cd522d | 2 | 0 |
| 2 | 740af67a | 2 | 0 |
| 3 | 94a98b2e | 3 | 0 |
| 4 | 88e05f86 | 2 | 0 |
| 5 | edf2b0bf | 2 | 0 |
| 6 | 2a5aa76e | 3 | 0 |
| 7 | a44eba0c | 3 | 0 |
| 8 | 5607ed6b | 2 | 0 |
| 9 | 16f947ea | 2 | 0 |
| 10 | 2c5a8535 | 2 | 0 |

3, 6 ve 7'de QEMU belge kapısı iki derleyiciyle 174 komut ve 115 konu
denetledi. 8'de belge ve seçici, diğerlerinde belge ve editör kapıları
koştu. 3, 6 ve 7'de de belge ve editör kapıları geçti.

9. **Ek 1.** Tree-sitter JS kaynak taslağı ve 34 adlandırılmış düğüm.
   GJS ile kuralların çağrılabildiği denendi. Alan adı mutasyonu rc=1.
   18 test geçti. Tree-sitter üretimi ve ayrıştırma sınanmadı.
10. **Ek 2.** LSP mevcut tam yanıtı, beş tür ve UTF-16 başlangıçları
    gerçek sunucuda ölçüldü. Bir sütun kaydırma mutasyonu reddedildi.
    C ve self, 2.112 dosyada eşit. 19 test geçti. Öneri belgeyle sınırlı.

## Ara tam takım 10

`e51b42dd` üzerinde `make -j10 --output-sync=target test_tumu_olcum`
08.39.25'te sıraya girdi. 09.39.59'da kilidi aldı, 10.09.55'te çıktı.
**268 kapı, 29 dk 55 sn, rc=0.** Geçici dizin 0 → 0. Editör kapısı
8,60 sn, 19/19, atlama yok. 2.112 kaynak, 2.062.800 geçerli kayıt,
0 fark. Beş süre bütçesi uyarısı vardı. ARM ağ 603,18 sn, x86 boru
515,70 sn, disk 257,89 sn, çekirdek önbelleği 245,10 sn ve belge15
149,65 sn. Tavan değişmedi. Günlükte `grep -ciE 'atland[ıi]|skipped'`
47 satır döndürdü. Buna önbellek isabetleri, sıfır atlama bildirimleri,
sahte koşucu testi ve eski mimari/host muafiyetleri de dahildir.
Bu sayı atlanmış kapı adedi değildir.

## Ana dalla birleşim

`git fetch origin main` ve `git merge origin/main` ile c8f5d05f alındı
(210be1fa). Beş çakışmada bu dalın içeriği korundu. boot/kabuk_yardim.dat,
boot/kilavuz.dat, test/ornekler/kem_os_kilavuz_indeks.kem ve
tests/drivers/Makefile.drivers 5464233d ile birebir aynı kaldı.
test/kapi_haritasi.tsv içinde 72'nin tek bloğu dışında tabanla fark yok.
Ana dalın derleyici, derleyici fikstürü ve LOOP değişiklikleri aynen alındı.
Yardım, kılavuz, dizin, yüzey, seçici, kayıt, alt Makefile ile lint ve
`git diff --check origin/main` geçti. Derleyiciler yeniden kuruldu.
`EDITOR_SELF=1 make calistir_editor_gramer` 19/19, 2.118 kaynak,
2.063.727 geçerli kayıt, 0 fark. Claude görev dosyası değişmedi.

## Son tam takım

Son koşum 10.11.58'de sıraya girdi. Beklerken Dalga 69 ana dala girdi.
10.37.35'te 5c54a821 de `git merge origin/main` ile alındı (d22ca40e).
Kaynak farkı kapı tablosundaki eski satır sırası ve sürücü Makefile'ının
sonundaki boş satırdı. İkisinde de ana dal düzeni korundu. Kök Makefile
ve test/kapi_haritasi.tsv birer yedi satırlık ek içeriyor. Sürücü
Makefile'ında ana dala göre fark yok. Lint ve seçici tekrar geçti.

`make -j10 --output-sync=target test_tumu_olcum` **d22ca40e** üzerinde
10.55.04'te kilidi aldı ve 11.19.52'de çıktı. **267 kapı, 24 dk 46 sn,
rc=0.** 560 calistir_ ölçüm satırının tümü rc=0. Geçici dizin 0 → 0.
Editör 8,47 sn, 19/19, atlama yok. 2.118 kaynak, 2.063.727 kayıt, 0 fark.
Ara takımdan farklı tek hedef calistir_uart_merhaba_bare_metal oldu.
Makefile bunu kernel.elf yeniden bağlanırken çağırıyor. `make -q build/kernel.elf`
rc=0, ayrıca `make calistir_uart_merhaba_bare_metal` rc=0.
Atlama metni içeren 47 satır vardı. Süre bütçesi uyarıları x86 boru
551,06 sn, ARM ağ 519,16 sn ve çekirdek önbelleği 209,74 sn. Geçmişe
göre 25 süre uyarısı vardı. Editör kapısı bu uyarılara girmedi.
Hiçbir tavan yükseltilmedi.

## Teslim özeti

Sekiz ana ve iki ek bölüm tamamlandı. On seçici ve iki tam takım yeşil.
19 editör testi, 11 olumsuz mutasyon/denetim grubu (3. bölümde iki ayrı
gramer mutasyonu). Ayrı eski lexer deneyi C72-001 açık. İndirme,
Linguist başvurusu, lisans seçimi, uzantı yayını ve rebase yapılmadı.
`git diff --name-only origin/main` 45 yol, biri değişmemiş görev dosyası.
Başlangıç 08.12, son doğrulama 11.20 TRT, kilit süreleri dahil yaklaşık
3 saat 8 dakika. İkinci onay koşumu entegrasyon betiğine ait.
