# Dalga 159 · Tanılar ve açık belgeler

## C159-001 · Bir yazım hatasından sonra dört örnekte ikinci tanı geliyor

[Ölçüm](codex159_olcum.tsv) satır numaralarıyla 23 ve 25 (`x++;` ve
`++x;`) iki P010, 45 (`else`) P130 ve P001, 48 (`için i in d`) P201
ve P070 verdi. Diğer 76 programın her birinde tek tanı var. Toplam
84 tanı, ilk tanıdan sonra 4 artık. Örneğin aşağıdaki kaynağı
`build/ornek.kem` olarak yazıp `build/kemgu --checkdump build/ornek.kem`
çalıştırınca her iki sürümde de P010 (1,53) ve P010 (1,54) çıkar.

```kem
işlev main() -> tam32 { değişken x: tam32 = 4; x++; ver x; }
```

Kurtarma akışı ve tanı sayısı korundu. Dört artık tanı da kapının
karşılaştırdığı dökümde kalır.

## C159-002 · Bazı yazımlar sözcükleyiciden ve ayrıştırıcıdan geçiyor

Örneğin aşağıdaki kaynakta `--checkdump` iki sürümde de T028 (1,62)
verir. `--token` iki ayrı VE_BIT gösterir. Türkçe bağlaç `ve`.

```kem
işlev f(a: mantıksal, b: mantıksal) -> mantıksal { ver a && b; }
```

Ayrıca `true`, `false`, `True`, `False`, `None`, `Some` için T002,
`int`, `bool`, `string` için T011 ve `"a" + 1` için T003 ölçüldü.
11 örnekte tip tanısına dokunulmadı. Bu adlar kullanıcı tanımlı
olabilir. Tablodaki doğru yazım yalnız gösterilen program içindir.
`--x;` ise iki eksi ile geçerli bir ifade deyimi, eksiltme yapmaz.
Bu nedenle 80 ret örneğine katılmadı.

## C159-003 · VS Code uzantısı kendiliğinden gelen tanıyı göstermiyor

`editor/vscode-kemgu/istemci.js` içinde `publishDiagnostics` alınırken
URI için istek kuyruğu boşsa ileti atılıyor. `tests/lsp153/oturum.py
Sunucu.test_komsu` artık açık ana dosya için iki T002 ve düzeltmeden
sonra boş liste alıyor. VSIX istemcisi bu yayınları ancak o dosya
için bekleyen bir işlem varsa işliyor. Kaydetmede diğer açık dosyaları
kapatıp yeniden açtırmayı sürdürüyor. Bu yüzden sunucunun seçici
davranışı uzantının ayrıca gönderdiği kapatma ve açma isteklerini
engellemiyor. İstemci kapsam dışı.

İlk denemede sunucu önce değiştirilen belgenin yanıtını verince hemen
ardından gönderilen kaydetme olayında önceki yayın yeni kuyruğa girebildi.
`tests/lsp153/kurulu.js` satır 41 iki T002 beklerken boş liste gördü.
Tüketicilerin yayını aynı değişikliğin yanıtından önce tamamlanınca
değiştirilmemiş kurulu VSIX sınaması art arda üç kez geçti. Bu sıra
50 değişiklikte ayrıca sınanıyor. Gerçek VS Code arayüzü açılmadı.
