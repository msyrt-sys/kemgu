# Dalga 256 öneri taraması

Taban b123fbe9f. Aynı kusuru bildiren satırlar tek karar taşıyor. 221 anahtarları [tanıklara](../../../tests/yama221/ornekler.py), yama adları [önceki deneylere](../codex221_yamalar/C221-ornekler.md) karşılık gelir. 221 koşucusunun sinama işleviyle 52 değişim adayı ve 22 sabit örneği yeniden ölçtüm. IR reddi, denetimi geçen örneğin Clang aşamasında durmasıdır.

| Öneri | Tabanda yeniden ölçüm | Sınıf ve karar |
|---|---|---|
| C252-001 | T020 kurucuyu söylemiyor | İleti, C256-001 |
| C252-002 | T009 yapı ve üye adı yok | İleti, C256-002 |
| C252-003 | L002 ikinci imhayı taşı diyor | İleti, C256-003 |
| C252-004 | Onarım241 test_bozma_hedefleri geçti | Ölçüm, kapanmış |
| C255-001 | Sabit için yeniden adlandırma 0, 1, 2. satırları içeriyor | Açık, editörün bağ çözümü ve metin düzenlemesi derleyici tanısı izninin dışında |
| C234-001 | P046 başka ad öneriyor | Kitap önerisi, tanı yeterli |
| C234-002, 003 | T002 artık iken koşulunu ve stdlib::ag adını veriyor | İleti, 235 ile kapanmış |
| C234-004 | stdlib/json.kem içinde U+0000 reddi sürüyor | Metin gösterimi, kitaplık kapsam dışı |
| C234-005 | Hız185 metin 4142 sonuç, 624 yük, 116 seç, 522 eşit geçti | Ölçüm, kapanmış |
| C237-001 | benzersiz ve dizi_kume_alti çağrıları | Açık, hız önerisi IR değiştirir |
| C237-002 | Döngüde kdl_metin_biriktir | Açık, hız önerisi IR değiştirir |
| C237-003 | Bayt kopyası ve kdl_metin_baytlardan_r | Açık, tahsis ve IR değişir |
| C237-004 | Üç kdl.yaz.i32 | Açık, sınır denetimi ve IR değişir |
| C237-005, C235-015 | denetle154 geçti, 122 belge | Belge, kapanmış |
| C235-013 | Eksik modül için denetim ve döküm tek, LLVM iki T040 | Açık, sözlük çift kaydı şart koşuyor, C256-005 |
| C235-014 | Atamada P131 ardından kapanışta sahte P001 | Kurtarma, C256-004 |
| C221-001, 007–009, 011 ve C235-005 | G398, G417d, G418, G419, G421 T013 veya T014 | Açık, G418 tip bağlamını genişletiyor |
| C221-002 | G400 ve 400o dönüş 42 | Kapanmış |
| C221-003 ve C235-001 | G411 T001, 411h dönüş 42 | Açık, başvuru tip çıkarımı |
| C221-004 ve C235-002 | G412 dört IR reddi, 412r G006 | Açık, kapanış yerleşimi ve IR değişir |
| C221-005 ve C235-003 | G414 tohum 1667 ölü ihlal kabul | Açık, üretici kapsam dışı |
| C221-006 ve C235-004 | G415 E003, 415v dönüş 42 | Açık, doğrusal kapsam ve 221 kapısı birlikte ele alınmalı, C256-006 |
| C221-010, 019 ve C235-006 | G420 T013, 420i ve 420m T043 | Açık, genişlik ve alıcı tip seçimi |
| C221-012 ve C235-007 | G422 iki IR reddi, 422b T014 | Açık, alan yerleşimi ve IR değişir |
| C221-013 ve C235-008 | G423 ve G423-sonuc T014 | Açık, dizi ve sonuç tipi birleştirme |
| C221-014 | G424 G006, 424a dönüş 42 | Ömür kanıtı gerekiyor |
| C221-015 ve C235-009 | G427 dönüş 42, 427a M001, 427t T001, 427p P010 | Yeni ret izinsiz, ifade konumu iletisi 235 ile kapanmış |
| C221-016 ve C235-010 | G520 ve 520s üretim duruyor | Varsayılan genişlik tip kararını ve IR üretimini değiştiriyor |
| C221-017 ve C235-011 | G523 altı T014 | Açık, kolların tiplerini birleştirme |
| C221-018 ve C235-012 | G524 T001, 524l L001 | Açık, kapanışın dönüş ve tüketim kuralları |
| C221-020 | Hız185 sıralama 263246 değer ve 81 saklama geçti | Ölçüm, kapanmış |
| C221-021, 022 | Hedef131 249 birim, bozma ve 5200 rastgele örnek geçti | İmza ve gövde ayırma, kapanmış |
