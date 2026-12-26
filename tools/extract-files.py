#!/usr/bin/env python3
"""Fill prebuilt/ from official Moto E13 firmware.

usage: extract-files.py VENDOR_BOOT_IMG VENDOR

VENDOR is vendor.img (needs fsck.erofs) or a folder holding the contents of /vendor.
Also needs the lz4 command.
"""
import hashlib
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

from vendor_boot import read_image, unpack_ramdisk

KNOWN_VENDOR_BOOT = {"1498f0322d65086d6df342bf5986e4937aafa5a1a6f5a176bdfa43210b5372e2": "TLAS33.105-285-7"}
TOUCH_FIRMWARE = ["ILITEK_FW", "mp.ini", "novatek_ts_fw.bin", "novatek_ts_mp.bin"]
FIRST_STAGE = "first_stage_ramdisk/"
MODULES = "lib/modules/"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def copy_touch_firmware(vendor, out):
    for name in TOUCH_FIRMWARE:
        source = vendor / "firmware" / name
        if not source.is_file():
            raise SystemExit(f"{source} not found")
        write(out / "touch_firmware" / name, source.read_bytes())


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    vendor_boot, vendor = Path(sys.argv[1]), Path(sys.argv[2])
    out = Path(__file__).resolve().parent.parent / "prebuilt"

    image = read_image(vendor_boot)
    digest = hashlib.sha256(image["raw"]).hexdigest()
    build = KNOWN_VENDOR_BOOT.get(digest)
    print(f"vendor_boot: {build or 'UNKNOWN BUILD, check the result carefully'} ({digest})")
    files = unpack_ramdisk(image["ramdisk"])

    if out.exists():
        shutil.rmtree(out)
    if vendor.is_dir():
        copy_touch_firmware(vendor, out)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["fsck.erofs", f"--extract={tmp}/vendor", str(vendor)], check=True,
                           stdout=subprocess.DEVNULL)
            copy_touch_firmware(Path(tmp) / "vendor", out)
    write(out / "dtb" / "sabahl.dtb", image["dtb"])
    for name, entry in files.items():
        if ".." in Path(name).parts or not stat.S_ISREG(entry.mode):
            continue
        if name.startswith(FIRST_STAGE):
            write(out / name, entry.data)
        elif name.startswith(MODULES) and (
            name.endswith(".ko") or name in (MODULES + "modules.load", MODULES + "modules.load.recovery")
        ):
            write(out / "modules" / name[len(MODULES):], entry.data)

    print(f"wrote {sum(1 for p in out.rglob('*') if p.is_file())} files to {out}")


if __name__ == "__main__":
    main()
