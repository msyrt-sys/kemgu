# Yalnız beklenen panik süreçlerinde kullanılır. Linux'ta core_pattern
# boruysa sıfır bayt sınırı da döküm yardımcısını başlatıyor. Bir bayt
# sınırıyla aynı SIGABRT ve stderr ölçülür. Konak ayarları değişmez.
panik_komutu=()
if [[ -r /proc/sys/kernel/core_pattern ]] &&
   [[ $(< /proc/sys/kernel/core_pattern) == '|'* ]] &&
   command -v prlimit >/dev/null && prlimit --core=1:1 -- true 2>/dev/null; then
    panik_komutu=(prlimit --core=1:1 --)
fi
