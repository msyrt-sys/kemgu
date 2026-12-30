# C206-001 · Yerel değişkenin işlev adıyla çakışması

Örneği `build/C206-001.kem` adıyla kaydedin. İlk değişkenin türü T.

```kem
işlev ilk<T>(d: Dizi<T>) -> T { ver d[0]; }
işlev dene<T>(d: Dizi<T>) -> T {
    değişken ilk = d[0];
    değişken x = ilk;
    x = d[1];
    ver x;
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2];
    ver dene(d);
}
```

`build/kemgu --check build/C206-001.kem` ve
aynı komutun `build/codegen` sürümü satır 5'te G004 ile 1 döndü.
İleti “İşlev veya kapanış değişkenine yeniden değer atanamaz.”
Yalnız yerel `ilk` bağlamasını ve kullanımını `baş` yapınca ikisi de
“tip kontrolu basarili” ile 0 döndü. Bu iki giriş aynı üreticiyi kullanıyor.

Öneri olarak G004'ün atamanın sağ yanındaki adı çözerken en içteki
yerel bağlamanın türüne öncelik vermesini sınayın. Gerçek işlev
değişkenine atama yine reddedilmeli. Birleştirmede yerel adı
`başlangıç` seçtim. Derleyici kaynağını değiştirmedim.
