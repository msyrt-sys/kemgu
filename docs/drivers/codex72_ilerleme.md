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
