# TWRP device tree for the Moto E13 (sabahl)

**Status: untested. This tree has never been booted on a phone.** Only try it if your bootloader is already
unlocked and you can restore stock firmware.

| | |
|---|---|
| Phone | Moto E13, XT2345-3, board `m170`, Unisoc T606 (UMS9230) |
| Stock build used | TLAS33.105-285-7 (Android 13) |
| Recovery location | `vendor_boot` (there is no recovery partition) |
| TWRP source | [twrp-12.1](https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp/tree/twrp-12.1) |

## Known limits
- **No access to encrypted data.** TWRP cannot read `/data` yet. Flashing images, sideloading and fastbootd do not need it.
- Do not use "Format Data" until someone has tested it.
- `vendor_boot` also starts normal Android. A bad image stops both, so keep the stock file for **your exact build**.
- Do not flash while a system update is waiting to finish.

## Build
Motorola's files are not included. Get them from official firmware for your build, then with `lz4` and `erofs-utils` 1.5 or newer installed:

    tools/extract-files.py vendor_boot.img vendor.img

Put this tree at `device/motorola/sabahl` in a twrp-12.1 checkout:

    export ALLOW_MISSING_DEPENDENCIES=true
    source build/envsetup.sh
    lunch twrp_sabahl-eng
    mka fs_config_files_system && mka vendorbootimage

Then compare the result with stock:

    tools/check-image.py out/target/product/sabahl/vendor_boot.img /path/to/stock/vendor_boot.img

The GitHub workflow runs the same steps.

## Test
Back up first, then flash only the slot in use (`fastboot getvar current-slot`):

    fastboot flash vendor_boot_a vendor_boot.img

To undo, flash the stock `vendor_boot.img` to the same slot. Please report whether TWRP starts, whether touch works and
which panel you have, and whether adb, fastbootd and normal Android still work.

## Credits
Values come from the stock firmware and [these notes](https://github.com/iwtga/moto-e13). The
[MotorolaE13](https://github.com/MotorolaE13) group found that images need a well-formed AVB footer. The
[X6525 tree](https://github.com/Seuj09/twrp_device_infinix_X6525) was a useful T606 reference. Written with AI assistance (Claude).
