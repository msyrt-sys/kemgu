# Codex Dalga 50 ilerlemesi

Çalışma dalı `codex/dalga50`, taban görev commit'i `925a7052`.
Onaylayıcı tam takımlar Spark üzerinde, yerel QEMU ile koşar.

## 1. Ağ aracı boru hattı ve TCP kapanışı

`calistir_bm_x86_ag_arac` güncel dalda da `-104` verdi. C50-001'de
iki ayrı derleyiciden paket kanıtı var. Spark'taki 30 yüklü taban
turunda 7 sıfırlama görüldü. Her tur iki CPU'ya sabit ve iki TCG yük
konuğuyla, bağımsız CPU çiftlerine dağıtılarak yürütüldü.

Düzeltmenin iki dalı ayrı mutasyonla sınandı. Alım FIN'inden sonraki
pencere ilanı geri getirilince iki derleyici de testten `15` ile çıktı.
`TIME_WAIT` RST işlemi geri getirilince iki derleyici de `16` ile çıktı.
Geri alımın ardından TCP testi, yerel `calistir_bm_x86_ag_arac` ve
`calistir_chatgpt_kopru` dil kartı ile 236 test geçti. İlk 50 yüklü
düzeltme turunda TCP sıfırlaması görülmedi. 49 tur kapının tamamını
geçti. Bir tur, arka plan işinin yarım seri satırını kapanış öncesi
başvuru çıktısına aldığı için kâhinde kırmızı verdi.

C50-002'de kaydedilen kapanış yarışı ayrı commit'te düzeltildi. Kâhin
çerçeve iadesiyle birlikte `nc` arka işinin tam çıkış satırını
bekliyor. Birleşik düzeltmelerle bağımsız 50 turluk kabul başladı.
