# Dalga 173 · H6 hız ölçümü

29 Aralık 2026, İstanbul. Dal `codex/dalga173`, taban `272a7394f`.
Paylaşımlı koşum eki gereği tam, geniş ve uzun takımları başlatmadım.
Her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 272a7394f`
ile seçimi önce sorguladım. Tam takım seçilirse bölüm kapılarını doğrudan koştum.
İndirme yapmadım. Konakta derleyici, LLVM, OVMF ve QEMU 8.2.2 hazırdı.

## A · 18.03–18.21

- Dalga 115 komut sayacı, 93 açılış işaretleri, 51 sürükleme, 111 bellek
  ve TCP düzenekleriyle iki ayrı tek vCPU oturumu. QMP ve PCAP ile çapraz
  denetim. İki süreç takımı aynı anda koşmadı.
- İlk denemelerde `>=` ayrımı, tamsayı dönüşümü ve eklentinin anahtar=değer
  parametreleri düzeltildi. Açılışın `TAHSIS PANIK` bellek satırını panik
  sayan denetim kabuk çıktısına taşındı. Beklenen #PF yalnız ilgili ELF'i bitirdi.
- `tools/hizos/olc.py` 35 kayıt, rc 0, 31,93 sn, atlama yok. Ham kayıt
  `build/h173/a2.log`. FAT sektör arama 51.065.686 komut. Üç diskin
  her birinde 32 istek, 131.072 bayt. Her iki TCP yönü 65.536 bayt.
  32 süreç dört sekizli grup. 32 yuva deneyi gerçek seçiciye yapay maske verir.
  Seçici `test_tumu` istedi.

## B · 18.21–18.22

- Konak aarch64, /boot altındaki NVIDIA çekirdekleri kullanıcıya kapalı.
  Aynı x86_64 OVMF konuğunda hazır Linux bulunmadığından alt sınırı seçtim.
  Ham A kaydından 30 oran hesapladım. Sıralı istekte 8×, dağınıkta 1×,
  TCP veri çerçevesinde 47/45. QMP görüntüsünde değişen piksel başına
  sunum 3,769–240,629×.
- `oranlar` üç ayrı bozmada tek baytlık sunumu, tek dağınık isteği ve
  tek TCP çerçevesini reddetti. Sağlam girdi rc 0. Seçim `test_tumu`.
