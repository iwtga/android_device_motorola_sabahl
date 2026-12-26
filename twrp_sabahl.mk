#
# Copyright (C) 2026 iwtga
#
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product, vendor/twrp/config/common.mk)
$(call inherit-product, device/motorola/sabahl/device.mk)

PRODUCT_DEVICE := sabahl
PRODUCT_NAME := twrp_sabahl
PRODUCT_BRAND := motorola
PRODUCT_MODEL := moto e13
PRODUCT_MANUFACTURER := motorola
