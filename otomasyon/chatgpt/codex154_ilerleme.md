# Dalga 154 · Belgeler (H8)

Taban `ab70cbbf`, dal `codex/dalga154`. Başlangıç 29 Aralık 2026 06.44 (+03).
Paralel koşum eki geçerli. Seçiciyi önce `python3 -B tools/kapi/kapi_secici.py --taban ab70cbbf`
ile okudum. Tam takım seçilirse `test_secili` de onu başlatacağından çalıştırmıyorum.

## A · Envanter ve ilk ölçüm (06.49)

- 128 Markdown, 6 ekran görüntüsü, 2 yük tablosu, 1 ham tanı kaydı ve kök README.
  Tarih ve kısa Git kimliği tabandaki son içerik değişikliğidir. Birleştirmeler
  ve toplu ad/bağ bakımı yerine içerik commit'i kullanıldı. Sınıf ilk incelemeye aittir.
- `python3 -B tools/belge/iddia154.py` konumu ve denetimi benzersiz bir
  `build/iddia154-*/iddialar.tsv` dosyasına yazdı. İlk tarama 1.464 yol, 590
  hedef geçişi, 427 bayrak, 1.115 tanı adayı, 15.395 sözcük eşleşmesi, 14.851
  sayı ve 1.134 komut adayı buldu. Düz yazıdaki eşleşmeler de adaydır.
- 809 kod bloğunda 214 kabul, beklenen 105 ret ve 490 uyuşmazlık.
  İlk ölçüm imza ve gövde parçalarını da tam program olarak denedi. Örneğin
  gövdesiz imzada P017, tek başına deyimde P001 geldi. Bunlar derleyici
  kusuru sayılmadı. Kılavuzdaki sekiz konuk programı gerçek çalışma zamanı
  girdileriyle geçti. Dil tanımında 48 kabul ve 69 ret (kod ve satır) geçti.
- Seçim `test_tumu` (envanter TSV dosyası eşlenmiyor). Bağımsız
  `make -j2 calistir_chatgpt_kopru` geçti, kart ve 322 test, 120,4 sn, atlama yok.
