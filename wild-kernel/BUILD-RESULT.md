# Wild kernel build result

## Build

- Device target: OnePlus 15R (`macan`)
- Kernel version: `6.12.81`
- Source base: LineageOS `kernel/common`, `android16-6.12-2026-06` at
  `215f632699682bd14b728cb2e20a57e5c7dc66bb`
- Wild release base: `v2.4.0-r3`
- Build environment: Ubuntu WSL, Clang/LLVM 21.1.8, bindgen 0.72.1, Rust 1.82.0
- Build type: full build into a fresh
  `out/wild-kernel-6.12.81-20261230-1701-r2/` output tree
- Build command exit code: `0`

## Artifacts

| Artifact | SHA-256 |
|---|---|
| `Image-6.12.81-android16-OP-WILD-20261230-1701-r2` | `29d861058983ade33f20bde9a18c58d7177da8278e259b07ecd289d382fe7452` |
| `AK3_OP15r_A16_6.12.81_KSUN_33776_SuSFS_v2.4.0_Lineage-port-20261230-1701-r2.zip` | `ad13895a98b6265dff2b0945ba97d7d987dadd255d22509871435c0df05728fb` |

The ZIP passed `unzip -t`. Its embedded `Image` SHA-256 matches the standalone
image. The package is attached to the repository's
[Wild 6.12.81 release](https://github.com/ashwini215/local_manifests_macan/releases/tag/wild-op15r-6.12.81-r2).

The build completed with three non-fatal compiler warnings: an unused `sd`
in the Wild scheduler patch, an unused `i` in the module-overlay integration,
and a logical-operator-parentheses warning in the SUSFS `smaps_rollup` guard.
The build uses `-Wno-error`.

## Limitations

The kernel was not flashed or boot-tested. Wild's 15R SM8845 vendor modules
were not built against this 6.12.81 kernel, so device module KMI and recovery
compatibility remain unverified. The AnyKernel package has `do.devicecheck=0`
and writes the `boot` partition.
