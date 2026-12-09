# Dalga 26 bulguları

## C26-009 — ARM virt USB

ARM virt QEMU 8.2.2, `qemu-xhci` denetleyicisini PCI `00:01.0` üzerinde gösterdi. QMP, aynı denetleyicide klavye ve USB MSD doğruladı. BAR0, 16 KiB ve 64 bit. Doğrudan çekirdek açılışından önce adres atanmamıştı.

ARM çekirdeğinin PCI ECAM/BAR kurulumu, xHCI yürütücüsü ve VFS için USB blok bağlama yolu tamamlanmadı. Bu konak ölçümü, konukta klavye veya depolama desteğini kanıtlamaz.
