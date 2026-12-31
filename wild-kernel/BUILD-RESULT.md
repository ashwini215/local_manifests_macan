# Wild kernel build result

## Build

- Device target: OnePlus 15R (`macan`)
- Kernel version: `6.12.81`
- Source base: LineageOS `kernel/common`, `android16-6.12-2026-06` at
  `215f632699682bd14b728cb2e20a57e5c7dc66bb`
- Wild release base: `v2.4.0-r3`
- Build environment: Ubuntu WSL, Clang/LLVM 21.1.8, bindgen 0.72.1, Rust 1.82.0
- Build type: fresh full build followed by a corrective SUSFS rebuild in
  `out/wild-kernel-6.12.81-20261231-r3/`
- Build command exit code: `0`

## Artifacts

| Artifact | SHA-256 |
|---|---|
| `Image-6.12.81-android16-OP-WILD-20261231-r3` | `4e1d44f0301e770b86e48370bc9105ee9d8c9bf97d48384c2b4a3389cf9b26bb` |
| `AK3_OP15r_A16_6.12.81_KSUN_33776_SuSFS_v2.4.0_Lineage-port-20261231-r3.zip` | `560baccdea2baf434f2133a3576f4bfc577fa8f914550d54f0dbc2f71fa2102a` |

The ZIP passed `unzip -t`. Its embedded `Image` SHA-256 matches the standalone
image. The package is attached to the repository's
[Wild 6.12.81 release](https://github.com/ashwini215/local_manifests_macan/releases/tag/wild-op15r-6.12.81-r3).
That release also provides the separate `force-adios.sh` boot-time helper.

The build completed with three non-fatal compiler warnings: an unused `sd`
in the Wild scheduler patch, an unused `i` in the module-overlay integration,
and a logical-operator-parentheses warning in the SUSFS `smaps_rollup` guard.
The build uses `-Wno-error`.

The resolved build config enables ADIOS and selects it as the default MQ
scheduler. Because the ROM may override that selection with BFQ during boot,
Wild's optional [`force-adios.sh`](force-adios.sh) userspace workaround is
provided separately; it is not installed by the AnyKernel ZIP.

The feature audit confirmed the resolved config/source includes KSUN 33776,
SUSFS v2.4.0, BBR, BBG, IPv4 TTL/IPv6 hop-limit, IP sets, IPv6 NAT, Unicode,
Droidspaces, NTSync, 900 mA SDP charging, USB-ADB Gate, ADIOS, and Wild's
`hide_adb_jdwp_sockets` patch. The JDWP/SUSFS socket check is placed before
the `i_mapping` null guard.

## Limitations

The kernel was not flashed or boot-tested. Wild's 15R SM8845 vendor modules
were not built against this 6.12.81 kernel, so device module KMI and recovery
compatibility remain unverified. The AnyKernel package has `do.devicecheck=0`
and writes the `boot` partition.
