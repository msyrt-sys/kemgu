# Codex Dalga 38 ilerleme kaydı

Taban `d2f265a7`, mevcut dal `codex/dalga38`. Tam takım kayıtları `build/` altında.

## 1 — QEMU envanteri ve ortak başlatıcı

QEMU komutları [envanterde](dalga38_qemu_envanteri.md). Linux make tarifleri,
kabuk ve Python alt süreçlerinde aynı başlatıcıyı kullanıyor. Başlatıcı her
açılışın mimarisini, hızlandırıcısını, makinesini ve CPU modelini kaydediyor.
Spark üzerinde iki gerçek QMP açılışı doğrulandı: ARM `virt,gic-version=3`
ve KVM, x86 `q35` ve TCG. Her iki QMP oturumu `quit` ile rc=0 döndü.
