# Editör gramerinin kapsamı

[EBNF](gramer.md) ve [Tree-sitter taslağı](../../tools/editor/tree-sitter-kemgu/grammar.js)
kaynak düzeyinde karşılaştırılır. İkili işleç kümeleri ve sıraları aynı.
Aşağıdaki satırlar seçili üretimlerdeki sözcük ve düğüm farklarıdır.
Bu denetim JavaScript çalıştırmaz ve tam dil eşdeğerliği kanıtlamaz.
Yenilemek için `python3 -B tools/belge/dil_editor.py --yaz` çalıştırılır.
Editörün kendi kapısı `make calistir_editor_gramer` ile çalışır.

| EBNF | Editör | Taslaktaki fark |
|---|---|---|
| `öğe` | `_ust` | Özellik bildirimi eksik. |
| `öğe` | `_ust` | Yöntem uygulaması eksik. |
| `öğe` | `sabit` | Küresel bildirimde değişken sözcüğü eksik. |
| `yapı` | `yapi` | Opak yapı niteleyicisi eksik. |
| `parametre` | `parametre` | Alıcı parametresi eksik. |
| `değiştirgen` | `tip_listesi` | Özellik sınırı eksik. |
| `alım` | `kullan` | Yıldızla alım eksik. |
| `seçim` | `kullan` | Seçili adlarla alım eksik. |
| `tip` | `tip` | İşlev tipi imzası eksik. |
| `tip` | `tip` | Vektör uzunluğu için sayı beklenmiyor. |
| `deyim` | `_deyim` | Bağımsız blok seçeneği yok. |
| `deyim` | `_deyim` | Assembly deyimi eksik. |
| `deyim` | `_deyim` | Güvensiz blok açıklaması eksik. |
| `kol` | `kol` | Kolda yalnız blok bekleniyor. |
| `desen` | `kol` | Desen yerine genel ifade bekleniyor. |
| `atom` | `_ifade` | Lambda eksik. |
| `atom` | `_ifade` | Yapı literali eksik. |
| `atom` | `_ifade` | Dizi literali eksik. |
| `önek` | `onek` | Değişebilir başvuru öneki eksik. |
| `ham` | `ham_metin` | Ham metin sıfır veya bir # ile sınırlı. |
| `deyim` | `atama` | Birleşik atamaları da kabul ediyor. |
| `niteleme` | `_ust` | Niteleyici sayısını ve sırasını sınırlamıyor. |
