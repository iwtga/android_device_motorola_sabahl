"""Read vendor_boot v4 images and the cpio ramdisk inside them."""
import struct
import subprocess
from collections import namedtuple

PAGE = 4096
Entry = namedtuple("Entry", "mode uid gid data")


def _align(n, size):
    return (n + size - 1) // size * size


def read_image(path):
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:8] != b"VNDRBOOT":
        raise SystemExit(f"{path}: not a vendor_boot image")
    version, page, kernel_addr, ramdisk_addr, ramdisk_size = struct.unpack_from("<5I", raw, 8)
    if version != 4 or page != PAGE:
        raise SystemExit(f"{path}: expected header v4 with 4096-byte pages, got v{version}/{page}")
    cmdline = raw[28:2076].split(b"\0")[0].decode()
    tags_addr, _name, header_size, dtb_size, dtb_addr = struct.unpack_from("<I16sIIQ", raw, 2076)
    _table_size, table_entries, _entry_size, _bootconfig = struct.unpack_from("<4I", raw, 2112)
    start = _align(header_size, PAGE)
    dtb_start = start + _align(ramdisk_size, PAGE)
    return {
        "size": len(raw),
        "addresses": (kernel_addr, ramdisk_addr, tags_addr, dtb_addr),
        "cmdline": cmdline,
        "ramdisk": raw[start:start + ramdisk_size],
        "ramdisk_count": table_entries,
        "dtb": raw[dtb_start:dtb_start + dtb_size],
        "raw": raw,
    }


def unpack_ramdisk(compressed):
    """Return {path: Entry} for an LZ4-compressed newc cpio. Needs the lz4 command."""
    cpio = subprocess.run(["lz4", "-dc"], input=compressed, stdout=subprocess.PIPE, check=True).stdout
    files, pos = {}, 0
    while cpio[pos:pos + 6] == b"070701":
        fields = [int(cpio[pos + 6 + 8 * i:pos + 14 + 8 * i], 16) for i in range(13)]
        mode, uid, gid, size, name_size = fields[1], fields[2], fields[3], fields[6], fields[11]
        name = cpio[pos + 110:pos + 109 + name_size].decode()
        data = _align(pos + 110 + name_size, 4)
        if name == "TRAILER!!!":
            return files
        files[name] = Entry(mode, uid, gid, cpio[data:data + size])
        pos = _align(data + size, 4)
    raise SystemExit("ramdisk is damaged: no cpio trailer found")
