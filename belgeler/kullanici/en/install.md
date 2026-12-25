# Build and run

Open a terminal in the repository root. Use Python 3.11 or newer.
Pick your host in the [package and build instructions](../../kurulum/README.md).
The first build starts from the matching LLVM seed in the repository.

- On Linux x86_64 or ARM64, install the Ubuntu packages in the Linux
  block. Run `make all build/kdl_runtime.o` as a regular user.
- On Windows x86_64 use MSYS2 UCRT64. Install the listed packages.
  Run both environment settings from the Windows block in the same
  terminal before `mingw32-make all build/kdl_runtime.o`.

Save the [tour example](tour.md) as `ilk.kem` in the repository root.
Use a fresh file. Run the three commands below. The last one prints 42.

```bash
./build/kemgu --llvm ilk.kem > build/ilk.ll
clang -O2 build/ilk.ll build/kdl_runtime.o -o build/ilk.exe
./build/ilk.exe
```

For the [VS Code extension](../../../tools/editor/vscode-kemgu),
set `kemgu.serverPath` to the absolute path of the compiler in
`build`. Include the executable name and the Windows extension when
applicable. Reload the window in a trusted workspace.

For the OS, follow the [Linux QEMU guide](../../kurulum/qemu.md).
Use the printed image directory. Changes in these snapshots disappear
at shutdown. Never write the test images to a physical disk.
