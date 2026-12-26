#
# Copyright (C) 2026 iwtga
#
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := device/motorola/sabahl

PRODUCT_USE_DYNAMIC_PARTITIONS := true
# The phone launched with API 33; twrp-12.1 does not know levels above 32.
PRODUCT_SHIPPING_API_LEVEL := 32

AB_OTA_UPDATER := true
AB_OTA_PARTITIONS += \
    boot \
    dtbo \
    odm \
    product \
    system \
    system_ext \
    vendor \
    vendor_boot \
    vendor_dlkm

PRODUCT_PACKAGES += \
    android.hardware.boot@1.2-impl \
    android.hardware.boot@1.2-impl.recovery \
    android.hardware.boot@1.2-service \
    fastbootd \
    update_engine_sideload

# vendor_boot also starts normal Android, so its first-stage files must be the stock ones.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(LOCAL_PATH)/prebuilt/first_stage_ramdisk,$(TARGET_COPY_OUT_VENDOR_RAMDISK)/first_stage_ramdisk)

# Touch controllers load their firmware from /vendor/firmware at runtime.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(LOCAL_PATH)/prebuilt/touch_firmware,$(TARGET_COPY_OUT_RECOVERY)/root/vendor/firmware)
