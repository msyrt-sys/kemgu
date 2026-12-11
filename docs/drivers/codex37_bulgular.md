# Dalga 37 — Bulgular

## C37-001. Poly1305 son toplamasında işaretsiz sözcük genişletme

C derleyicisinin ürettiği IR, `sabitsüre<dtam32>` sözcüklerini `sabitsüre<dtam64>` türüne genişletirken işaret genişletmesi kullandı. Tam genişlikte değerde hatalı taşıma RFC 8439 etiketinin on altı baytından ikisini değiştirdi. Örneğin beklenen `1ae10b594f09e26a7e902ecbd0600691`, ölçülen `1ae10b594e09e26a7d902ecbd0600691` idi. Son toplamada iki terim 32 bit maskesiyle sıfır genişletiliyor. C ve öz, RFC vektörlerinde ve 1.000 tohumlu AEAD girdisinde aynı sonuçları verdi.
