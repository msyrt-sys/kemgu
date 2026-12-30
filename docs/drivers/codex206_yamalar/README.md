# C206-001 · Yerel değişkenin işlev adıyla çakışması

[On bir satırlık örnekte](C206-001.kem) ilk değişkenin türü T.
`build/kemgu --check docs/drivers/codex206_yamalar/C206-001.kem` ve
aynı komutun `build/codegen` sürümü satır 5'te G004 ile 1 döndü.
İleti “İşlev veya kapanış değişkenine yeniden değer atanamaz.”
Yalnız yerel `ilk` bağlamasını ve kullanımını `baş` yapınca ikisi de
“tip kontrolu basarili” ile 0 döndü. Bu iki giriş aynı üreticiyi kullanıyor.

Öneri olarak G004'ün atamanın sağ yanındaki adı çözerken en içteki
yerel bağlamanın türüne öncelik vermesini sınayın. Gerçek işlev
değişkenine atama yine reddedilmeli. Birleştirmede yerel adı
`başlangıç` seçtim. Derleyici kaynağını değiştirmedim.
