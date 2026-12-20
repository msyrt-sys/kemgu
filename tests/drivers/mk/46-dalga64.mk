
.PHONY: test-dalga64
test-drivers: test-dalga64
test-dalga64:
	+@$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE)
	@python3 -B tests/qemu/dalga64_test.py -v
