# MAVLink seri maliyeti

İki kip de 40 bayt KG1 başlığı ve 16 bayt etiket taşır. Küçük uçlu
iki baytlık KG boyu ve KG kaydı birlikte COBS kodlanır, sonuna sıfır
konur. En büyük 280 bayt MAVLink paketiyle bile tampon 341 bayttır.
Hesap 57600 bit/sn, 8N1, her baytta 10 bit, tek yön, kırpılmamış
yük, açılış ve canlılık trafiği hariç. OTP tüketimi yön başınadır.

| İleti | MAVLink (B) | Ek yük (B) | Hat (B) | Süre (ms) | OTP (B) |
|---|---:|---:|---:|---:|---:|
| HEARTBEAT | 21 | 60 | 81 | 14.06 | 53 |
| ATTITUDE | 40 | 60 | 100 | 17.36 | 72 |
| GLOBAL_POSITION_INT | 40 | 60 | 100 | 17.36 | 72 |
| BATTERY_STATUS | 66 | 60 | 126 | 21.88 | 98 |
| STATUSTEXT | 66 | 60 | 126 | 21.88 | 98 |
| İmzalı COMMAND_LONG | 58 | 60 | 118 | 20.49 | 90 |
| İmzalı PARAM_REQUEST_LIST | 27 | 60 | 87 | 15.10 | 59 |
| Üst sınır | 280 | 61 | 341 | 59.20 | 312 |
