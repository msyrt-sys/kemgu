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

## C159-004 · Yerleşik bellek sabit kalmadı

30 açık belge, bir doğrudan tüketici, 28 ilgisiz belge ve diskteki
sürümü değişmeyen bir komşu kullandım. Komşuda bir adı 500 kez bozup
geri koydum (250 çift). Her tam metin değişikliğinden sonraki istek
yanıtına dek tüm yayınları saydım. Taban yalnız komşuyu yayımladı.
Yeni sürüm her değişiklikte tüketiciyi ve komşuyu birer kez yayımladı.
Süreler paylaşımlı makinede tek koşumdan, her iki ikili de optimize.

| İkili | Ortanca ms | p95 ms | En çok ms | İlk ve son RSS, KiB | İlk 50 sonrası aralık, KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 518438db0 | 0,046 | 3,043 | 4,685 | 4116 → 5216 | 4324–5216 |
| Dalga 159 | 0,108 | 3,525 | 6,465 | 5116 → 5644 | 5320–5644 |

`/proc/PID/status` üzerinden ölçülen artış son sürümde 528 KiB.
İlk 50 değişiklikten sonraki açıklık 324 KiB. Mevcut LSP testlerinin
2048 KiB sınırının altında kaldığı için kapı yeşil. Sıfır büyüme doğrulanmadı.

Ek deneyde araya istek koymadan 10.000 değişiklik gönderdim. İlk 500
sonrasında tabanda 5148 → 6740 KiB, yeni sürümde 5328 → 6908 KiB
ölçtüm. Doğrusal eğimler sırasıyla 0,1621 ve 0,1604 KiB/değişiklik.
RSS tek başına sızıntı kanıtı sağlamaz. Tahliye veya çalışma zamanı
kurallarında değişiklik yapılmadı.

```sh
python3 -B tests/lsp159/komsu.py build/d159/once --taban
python3 -B tests/lsp159/komsu.py build/kemgu
python3 -B tests/lsp159/komsu.py build/d159/once --taban --uzun
python3 -B tests/lsp159/komsu.py build/kemgu --uzun
```
