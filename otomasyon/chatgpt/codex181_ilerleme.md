# Dalga 181 · H5

Başlangıç 29 Aralık 19.55 TSİ. Görev commit'i `93193aeb0`, paket tabanı `af92eeb50`. En çok -j2, QEMU kapıları seri. Seçici her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 93193aeb0` ile önizlendi. Tam takım veya yasaklı hedef seçilirse paralel koşum eki gereği yalnız ilgili kapılar koşuldu.

## 1. K-1 · 19.59

- 600 ve 500 ms gecikmeli AP'lerde eski ortak sayaç 12, yalnız sayaç onarımı geç AP'de 16, tam onarım 0, geri alma 12. AP yayımı iptal kaydını ezmiyor. Zaman aşımında BSP aynı sayfayı koruyup INIT gönderiyor.
- Seçici tam takıma düştü. `calistir_onarim181 calistir_hiz174 calistir_bm_x86_smp_ap` geçti. Yedi AP modeli 11400 µs. QEMU TCG 2/4/8 CPU ve dört CPU'lu UEFI kabuğu, QMP'de ayrı yığınlar ve CR3 doğrulandı. Atlama yok.
