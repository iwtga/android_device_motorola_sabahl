#!/usr/bin/env python3
"""Compare a built TWRP vendor_boot.img with the stock one.

usage: check-image.py BUILT_IMG STOCK_IMG

Passing means the image is put together correctly. It does not prove that it boots.
"""
import stat
import struct
import sys

from vendor_boot import read_image, unpack_ramdisk

TOUCH = ["ILITEK_FW", "mp.ini", "novatek_ts_fw.bin", "novatek_ts_mp.bin"]
failures = 0


def check(label, ok, detail=""):
    global failures
    failures += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {label}{'' if ok or not detail else ': ' + detail}")


def footer_ok(raw):
    magic, _major, _minor, _size, offset, length = struct.unpack(">4sIIQQQ", raw[-64:-28])
    return magic == b"AVBf" and raw[offset:offset + 4] == b"AVB0" and offset + length <= len(raw) - 64


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    built, stock = read_image(sys.argv[1]), read_image(sys.argv[2])
    check("image fills the partition exactly", built["size"] == stock["size"], str(built["size"]))
    check("load addresses match stock", built["addresses"] == stock["addresses"], str(built["addresses"]))
    check("stock kernel options kept", stock["cmdline"].rsplit(" buildvariant=")[0] in built["cmdline"], built["cmdline"])
    check("one ramdisk, like stock", built["ramdisk_count"] == stock["ramdisk_count"] == 1, str(built["ramdisk_count"]))
    check("device tree identical", built["dtb"] == stock["dtb"])
    check("AVB footer well formed", footer_ok(built["raw"]))

    new, old = unpack_ramdisk(built["ramdisk"]), unpack_ramdisk(stock["ramdisk"])
    modules = [n for n in old if n.startswith("lib/modules/") and n.endswith(".ko")]
    bad = [n for n in modules if n not in new or new[n].data != old[n].data]
    check(f"{len(modules)} kernel modules identical", bool(modules) and not bad, ", ".join(bad[:5]))
    for name in ("lib/modules/modules.load", "lib/modules/modules.load.recovery"):
        check(f"{name} order matches", name in new and new[name].data.split() == old[name].data.split())

    first = [n for n in old if n.startswith("first_stage_ramdisk/") and stat.S_ISREG(old[n].mode)]
    bad = [n for n in first if n not in new or new[n].data != old[n].data]
    check(f"{len(first)} first-stage files identical", bool(first) and not bad, ", ".join(bad[:5]))
    bad = [n for n in first if "/bin/" in n and not (n in new and new[n].mode & 0o100)]
    check("first-stage tools executable", not bad, ", ".join(bad))

    check("touch firmware present", all(f"vendor/firmware/{n}" in new for n in TOUCH))
    check("USB setup present", "init.recovery.ums9230_1h10_go.rc" in new)
    check("TWRP interface present", "twres/ui.xml" in new or any(n.startswith("twres/") for n in new))
    check("recovery program present", "system/bin/recovery" in new)
    print(f"\n{failures} problem(s)")
    sys.exit(bool(failures))


if __name__ == "__main__":
    main()
