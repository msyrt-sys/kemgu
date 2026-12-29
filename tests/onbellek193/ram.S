// Virt makinesinde bağımsız 64 MiB deneyi, yalnız PL011'e tek sonuç satırı.
.text
.global _start
_start:
    mov x0, #0x40300000
    mov sp, x0
    bl ram193
    add w0, w0, #48
    mov x1, #0x09000000
    str w0, [x1]
    mov w0, #10
    str w0, [x1]
1:  wfi
    b 1b
.global kdl_panik
kdl_panik:
    b 1b
