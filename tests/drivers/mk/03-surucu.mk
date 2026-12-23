
onkosul:
	$(MAKE) -f Makefile $(KEMGU) build/kdl_runtime.o build/kdl_runtime_mmio.o

calistir_blk_oku_test: onkosul
	@echo "--- D9 blk_oku host-mock testi ---"
	$(KEMGU) --llvm $(DTESTS)/virtio_blk_oku_test.kem > build/_d_blkoku.ll 2>build/_d_blkoku.err
	clang -x ir build/_d_blkoku.ll -x none $(RT) -o build/_d_blkoku$(EXE) 2>build/_d_blkoku.cerr
	./build/_d_blkoku$(EXE)
	@echo "  blk_oku: GECTI (exit 0) — basari+veri, IOERR, UNSUPP, GecersizSektor, DescriptorTukendi, TamamlanmaYok"

calistir_mmio_mock_test: onkosul
	@echo "--- D1 virtio_mmio host-mock testi ---"
	$(KEMGU) --llvm $(DTESTS)/virtio_mmio_mock_test.kem > build/_d_mmiomock.ll 2>build/_d_mmiomock.err
	clang -x ir build/_d_mmiomock.ll -x none $(RT) -o build/_d_mmiomock$(EXE) 2>build/_d_mmiomock.cerr
	./build/_d_mmiomock$(EXE)
	@echo "  virtio_mmio_mock: GECTI (exit 0)"

calistir_duzenle_pano:
	@bash tests/drivers/uygulama/duzenle_pano_harness.sh

calistir_tcp_kayip_pcap:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_tcp_kayip_pcap; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): TCP yeniden iletim pcap sayımı'; \
	fi

_calistir_tcp_kayip_pcap: $(X86_KAHIN_ON)
	@bash tests/drivers/ag/tcp_kayip_pcap_harness.sh

.PHONY: calistir_tcp_sack _calistir_tcp_sack
calistir_tcp_sack:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_tcp_sack; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): TCP SACK pcap'; \
	fi

_calistir_tcp_sack: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/tcp_sack_test.kem
	@bash tests/drivers/ag/tcp_sack_harness.sh

calistir_tcp_coklu calistir_dhcp_kira calistir_http_kalici calistir_usb_yuk calistir_disk_dolu calistir_ps_qmp calistir_seri_qmp calistir_fsck_qmp calistir_rota_qmp:
	+@if command -v qemu-system-x86_64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@; \
	else \
		echo 'ATLANDI (QEMU veya OVMF yok): $@'; \
	fi

_calistir_tcp_coklu: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh tcp_coklu

_calistir_dhcp_kira: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh dhcp_kira

_calistir_http_kalici: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh http_kalici

_calistir_rota_qmp: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh rota_qmp

_calistir_fsck_qmp: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh fsck_qmp

_calistir_seri_qmp: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/usb/seri_test.kem
	@bash tests/drivers/dalga24_kabuk_harness.sh seri_qmp

_calistir_ps_qmp: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga24_kabuk_harness.sh ps_qmp

_calistir_usb_yuk: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga24_depolama_harness.sh usb_yuk

_calistir_disk_dolu: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga24_depolama_harness.sh disk_dolu
