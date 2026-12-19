# G6 cAVS ve klasik Intel HDA

8086:06c8 sınıf 040300 için BAR0 kullanılır. BAR4 DSP penceresidir.
040100 ve 040380 için önceki DSP atlama kuralı korunur. Fiziksel G6
üzerinde sınıfı ve BAR0 değerini rapordan doğrulayın. 0x4000100000
örneği bir adres sabiti olarak sürücüye girmez.

## Linux davranışıyla karşılaştırma

Başvuru Linux 6.17 kaynak ağacıdır. Yerel başlıklar
`include/sound/hdaudio.h` ve `include/sound/hda_register.h` ile
işlevler ve yazmaçlar kontrol edildi. Bu koşucuda tam Linux kaynak
ağacı yok. Aşağıdaki süreler KEMGU'nun kendi sınırlarıdır.

| Linux kaynağı ve giriş noktası | KEMGU davranışı |
|---|---|
| `sound/pci/hda/hda_intel.c`, `AZX_DCAPS_INTEL_SKYLAKE`, `azx_init_pci` | HDA uyumlu işlevde PCI TCSEL 0x44 alt üç bitini temizle. Üst bitleri koru. Intel'in tutarlı DMA yolunu kullan. Başka yongalara ait snoop bitlerini ve DSP kayıtlarını değiştirme. |
| `sound/hda/hdac_controller.c`, `snd_hdac_bus_reset_link`, `snd_hdac_bus_enter_link_reset`, `snd_hdac_bus_exit_link_reset` | Kesme ve komut DMA'sını durdur. GCTL.CRST bitini temizle, okuma onayını bekle, sonra kur ve tekrar oku. Sıfırda en az 100 µs, çıkıştan sonra en az 1 ms bırak. İki geçişin her biri en çok 10 tik bekler. |
| Aynı dosya, `snd_hdac_bus_init_chip` | STATESTS 0x0e alt 15 bitindeki adayları ayrı ayrı sorgula. Bir bit yalnız bağlantı bildirimidir. Satıcı kimliği ve analog yol için geçerli yanıt gerekir. |
| Aynı dosya, `snd_hdac_bus_init_cmd_io` ve `snd_hdac_bus_stop_cmd_io` | 256 giriş desteğini denetle. CORB ve RIRB adreslerini iki sözcük olarak yaz. İşaretçileri sıfırla. Önce yanıt DMA'sını aç. Durdurmada iki kontrolün bit 1 onayını sınırlı bekle. DMA açıkken sayfa iade edilmez. |
| `sound/hda/hdac_stream.c`, `snd_hdac_stream_stop`, `snd_hdac_stream_reset` | SDnCTL.RUN temizlenir ve okunur. SRST giriş ve çıkışı ayrı ayrı onaylanır. Komut halkası ile PCM akışı farklı DMA motorlarıdır. |

QEMU intel-hda klasik yazmaçları sınar. cAVS DSP, HDMI güç kuyusu,
ALC897 jak algısı ve fiziksel hoparlör için ayrıca G6 ölçümü gerekir.
