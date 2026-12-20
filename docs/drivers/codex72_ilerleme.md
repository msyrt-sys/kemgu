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
   lint geçti. Birleşim ve PR, iki ek bölüm ve ara takımdan sonra.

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

9. **Ek 1.** Tree-sitter JS kaynak taslağı ve 34 adlandırılmış düğüm.
   GJS ile kuralların çağrılabildiği denendi. Alan adı mutasyonu rc=1.
   18 test geçti. Tree-sitter üretimi ve ayrıştırma sınanmadı.
10. **Ek 2.** LSP mevcut tam yanıtı, beş tür ve UTF-16 başlangıçları
    gerçek sunucuda ölçüldü. Bir sütun kaydırma mutasyonu reddedildi.
    C ve self, 2.112 dosyada eşit. 19 test geçti. Öneri belgeyle sınırlı.
