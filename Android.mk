#
# Copyright (C) 2026 iwtga
#
# SPDX-License-Identifier: Apache-2.0
#

LOCAL_PATH := $(call my-dir)

ifeq ($(TARGET_DEVICE),sabahl)
include $(call all-subdir-makefiles,$(LOCAL_PATH))
endif
