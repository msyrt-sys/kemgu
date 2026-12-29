# G540 · Dil sunucusunun oturum belleği

## Ömürler

| Veri | Doğduğu yer | Gerekli ömür | Tabandaki davranış |
|---|---|---|---|
| Standart girdi tutamacı | `ls_oku`, her çerçevede `dosya_ac` | Başlık ve gövde okunana kadar, EOF ve geçersiz boy dahil | Kapatılmıyor. Her okumada yeni yuva süreç sonuna kadar açık. |
| Standart çıktı | `lsp_calistir` ikili kip açılışı, `ls_gonder` boşaltması | Kip oturum boyunca, boşaltma başına bir tutamaç | İlk açılış sabit, her yanıtın boşaltma tutamacı hemen bırakılıyor. |
| Evre ve yuva doluluğu (`ev`, `du`) | `lsp_calistir`, ilk açılış | Evre kapanışa, yuva belge kapanana kadar | `didClose` yuvayı boşaltır, `didOpen` yeniden kullanır. Kapasite eşzamanlı belge tepesine bağlı. |
| URI ve normal yol (`ur`, `iz.yol`) | Yeni yuvada `didOpen` | Belge kapanana kadar | Kapanışta boş dizgi, eski değer sonraki tahliyede kök değil. |
| Belge metni (`ic`) | Açış, değişiklik, kayıt | Sonraki sürüm ya da kapanışa kadar | Aynı yuva güncellenir, kapanışta temizlenir. |
| Bağımlılık yolları (`iz.bag`) | Her `ls_incele` çağrısında yeni liste | Kök yeniden incelenene ya da kapanana kadar | Yeniden incelemede değiştirilir, kapanışta boş liste konur. |
| Çerçeve, JSON, çözümleme ağacı, tanı ve yanıt tamponları | `ls_oku`, `ls_isle` ve alt çağrılar | İstek sonuna kadar | Canlı köklere yazılmayanlar sonraki bölge tahliyesinde bırakılır. İlk eşik öncesi sabit taban oturumla biter. |

`dosya_kapat` standart girdide işletim sisteminin akışını açık tutup KEMGU
yuvasını serbest listeye döndürür. Çalışma zamanı bu listeyi yeniden kullanır.
Dosya tanıtıcısı saymak aynı akışa ait bu ayrı yuvaları göstermez.
