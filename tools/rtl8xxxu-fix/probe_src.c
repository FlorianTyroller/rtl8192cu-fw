// probe_src.c - compile-time layout of struct rtl8xxxu_priv for the kernel.org sources in stock/
// and in patched/, read out of the object files. Never loaded into the kernel. The numbers for
// stock/ must equal what the running module uses (read out of rtl8xxxu.ko): mutex at +392, buffer
// at +404, size 0x67c. Built twice: make SRCDIR=stock ; make SRCDIR=patched
#include <linux/module.h>
#include <linux/stddef.h>
#include <linux/usb.h>
#include "rtl8xxxu.h"

const unsigned long probe_src[] = {
	0x70727363UL,                               /* "prsc" */
	offsetof(struct rtl8xxxu_priv, usb_buf_mutex),
	offsetof(struct rtl8xxxu_priv, usb_buf),
	offsetof(struct rtl8xxxu_priv, h2c_mutex),
	sizeof(struct rtl8xxxu_priv),
	sizeof(struct mutex),
	L1_CACHE_BYTES,
};
