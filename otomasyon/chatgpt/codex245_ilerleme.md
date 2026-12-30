# Dalga 245 · Yerel ilerleme

Taban 3043b446a, görev 77a957a26. Kullanıcının son talimatıyla derleyici kaynakları sabit.
Deneyler ayrı dizinde, 8 GiB sınırla. Tam takım, geniş takım ve dayanıklılık takımı çalıştırılmıyor.

1. Evreler. Dört girdide sayaçlı ve asıl derleyicinin IR, tanı ve çıkışları eşleşti.
   Linux donanım sayacı kapalı (perf_event_paranoid=4). Dinamik LLVM komutlarını saydım.
2. Dört biçimde 16 katlama örneği, dört ana girdide en pahalı 15 işlev.
   İlk ölçümde son girilen işlev çağıran sanılıyordu. Doğrudan çağrı yerini
   işaretleyip tekrarladım. Birleştirmelerin 455 515'i tam64_str içinden geldi.
   Sabit zinciri ve çıplak işlev listesi için karesel alt yollar bulundu.
3. İlk deney kopyası. Dört girdide aynı IR ve çıkış. Derleyicide ayrıştırma
   196 223 → 23 277 büyütme, üretim 854 608 → 208 443 birleştirme.
   1000 satırda üretimin bölge istekleri bayt olarak arttı. İkinci turda incelenecek.
4. Üç yapısal sorunun deney tablosu. Sabit zinciri (256 terim)
   45 423 213 → 9 409 922 dinamik LLVM komutu. Dört ana çıktı aynı.
   İlk test_secili belge15 dahil geçtiği noktadan sonra erken eklenmiş
   iki harita satırında durdu. Dosyaların commit'inden sonra yeniden sınanacak.
