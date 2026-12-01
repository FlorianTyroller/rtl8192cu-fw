/* readprobe.c - pairs of control-IN transfers with microsecond timing, for the wedge
 * investigation of the RTL8188CUS stick (see readprobe.py, which explains why and acts as
 * the supervisor that runs this only in the quiet stretch after a scan).
 *
 * It never writes a register: every transfer is a control-IN (bmRequestType 0xC0,
 * bRequest 0x05, REALTEK_USB_READ in rtl8xxxu_core.c) through usbfs.
 *
 * One pair: the predecessor read (reg:len), a pause, the victim read (4 bytes of a
 * register whose value is known). The pause (--mode):
 *   q        the victim is submitted right after the predecessor (queued behind it)
 *   t<N>     the victim is submitted N µs after the predecessor was submitted
 *   w<N>     a tight poll until the predecessor is reaped, N µs more, then the victim
 * By default the victim uses the predecessor's data buffer when that is through
 * (--separate-buffers gives it its own).
 *
 * Before every pair and after it the tool reads what is new in the usbmon capture; at
 * the first write of a register that rtl8xxxu_config() writes it stops (exit code 3):
 * the predecessor must not come to lie right before one of the driver's own reads inside
 * a channel change. Exit codes: 0 all pairs done, 3 stopped by the gate, 4 error.
 *
 * Output: one line per wrong answer, then one summary line
 *   readprobe pred=<reg>:<len>|none mode=<m> victim=<reg> pairs=<n> wrong=<n> aborted=<n>
 *
 * Usage: readprobe --device /dev/bus/usb/001/013 --capture /var/log/usbmon-wifi.log
 *        [--pred 01cc:1] --victim 0884 --expect 0x4d5 --mode t300 [--pairs 1000]
 *        [--max-ms 2000] [--separate-buffers]
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/usbdevice_fs.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define VICTIM_LEN 4
#define REAP_TIMEOUT_S 5

struct req {
	struct usbdevfs_urb urb;	/* usercontext = &urb, so the kernel's answer identifies it */
	unsigned char buf[12];		/* setup packet, then the data area */
	int reg, len;
};

static int fd = -1, cap_fd = -1;
static const char *capture_path = "/var/log/usbmon-wifi.log";
static struct req ra, rb;		/* predecessor; victim (its own or the predecessor's buffer) */
static struct req *pending[2];
static int npending;
static const char *signs[] = {		/* control-out submits of registers rtl8xxxu_config() writes */
	" 40 05 0550 ", " 40 05 0608 ", " 40 05 0e08 ", " 40 05 086c ", " 40 05 0838 ", " 40 05 0603 ",
	" 40 05 0800 ", " 40 05 0900 ", " 40 05 0884 ", " 40 05 0824 ", " 40 05 0840 ", NULL
};

/* REG_EFUSE_CTRL .. REG_EFUSE_TEST and REG_efuse... 0x00cf of rtl8xxxu_regs.h: this tool only
 * reads, but keeps away from them like the write tools do. */
static int refused(unsigned reg)
{
	return (reg >= 0x0030 && reg <= 0x0037) || reg == 0x00cf;
}

static uint64_t now_us(void)
{
	struct timespec ts;
	clock_gettime(CLOCK_MONOTONIC, &ts);
	return (uint64_t)ts.tv_sec * 1000000u + ts.tv_nsec / 1000;
}

static void spin_us(unsigned us)
{
	uint64_t end = now_us() + us;
	while (now_us() < end)
		;
}

static int submit(struct req *r, unsigned reg, unsigned len, unsigned char *buf)
{
	unsigned char *b = buf ? buf : r->buf;
	memset(&r->urb, 0, sizeof(r->urb));
	r->urb.type = USBDEVFS_URB_TYPE_CONTROL;
	r->urb.endpoint = 0;
	r->urb.buffer = b;
	r->urb.buffer_length = 8 + len;
	r->urb.signr = 0;
	r->urb.usercontext = &r->urb;
	b[0] = 0xc0; b[1] = 0x05;			/* vendor, REALTEK_USB_CMD_REQ */
	b[2] = reg & 0xff; b[3] = (reg >> 8) & 0xff;	/* wValue = register */
	b[4] = 0; b[5] = 0;				/* wIndex */
	b[6] = len & 0xff; b[7] = (len >> 8) & 0xff;	/* wLength */
	r->reg = reg; r->len = len;
	if (ioctl(fd, USBDEVFS_SUBMITURB, &r->urb) < 0)
		return -1;
	pending[npending++] = r;
	return 0;
}

/* Reaps one finished transfer (non-blocking unless block). Returns it, or NULL. A finished
 * transfer whose URB had an error status is returned too (urb.status < 0). */
static struct req *reap(int block)
{
	struct usbdevfs_urb *u = NULL;
	int i;
	if (npending == 0)
		return NULL;
	ioctl(fd, block ? USBDEVFS_REAPURB : USBDEVFS_REAPURBNDELAY, &u);
	if (!u)
		return NULL;			/* EAGAIN (nothing ready) or EINTR; a finished URB with an error
						   status is reaped too: the kernel sets *arg and returns -errno */
	for (i = 0; i < npending; i++)
		if (pending[i]->urb.usercontext == u) {
			struct req *r = pending[i];
			pending[i] = pending[--npending];
			return r;
		}
	fprintf(stderr, "readprobe: reaped a transfer that was not submitted\n");
	exit(4);
}

static int wait_all(void)
{
	while (npending > 0)
		if (!reap(1))
			usleep(100);
	return 0;
}

static uint32_t value(struct req *r)
{
	unsigned char *b = r->urb.buffer + 8;
	if (r->urb.status < 0 || r->urb.actual_length != r->len)
		return 0;
	return b[0] | (uint32_t)b[1] << 8 | (uint32_t)b[2] << 16 | (uint32_t)b[3] << 24;
}

static int ok(struct req *r)
{
	return r->urb.status == 0 && r->urb.actual_length == r->len;
}

/* The gate: new lines of the capture since the last call. Returns 1 if one of them is a
 * control-out submit of a register rtl8xxxu_config() writes. */
static int gate_hit(void)
{
	static char rest[512];
	static size_t nrest;
	char buf[65536 + sizeof(rest) + 1], *line, *next, *end;
	ssize_t n;
	size_t total;
	struct stat st;
	int hit = 0;

	if (cap_fd < 0) {
		cap_fd = open(capture_path, O_RDONLY | O_NONBLOCK);
		if (cap_fd < 0)
			return 0;
		lseek(cap_fd, 0, SEEK_END);	/* only what is written from now on */
		nrest = 0;
	}
	if (fstat(cap_fd, &st) == 0 && (off_t)st.st_size < lseek(cap_fd, 0, SEEK_CUR)) {
		lseek(cap_fd, 0, SEEK_SET);	/* rotated with copytruncate: read the new file from its start */
		nrest = 0;
	}
	memcpy(buf, rest, nrest);
	total = nrest;
	while (total < sizeof(buf) - 1) {
		n = read(cap_fd, buf + total, sizeof(buf) - 1 - total);
		if (n <= 0)
			break;
		total += n;
	}
	end = buf + total;
	*end = 0;
	line = buf;
	while ((next = memchr(line, '\n', end - line)) != NULL) {
		*next = 0;
		if (strstr(line, "S Co:")) {
			int i;
			for (i = 0; signs[i]; i++)
				if (strstr(line, signs[i]))
					hit = 1;
		}
		line = next + 1;
	}
	nrest = end - line;
	if (nrest > sizeof(rest))
		nrest = sizeof(rest);
	memcpy(rest, line, nrest);
	return hit;
}

static void on_alarm(int sig)
{
	(void)sig;
	fprintf(stderr, "readprobe: no completion for a transfer; giving up\n");
	exit(4);
}

static unsigned long parse_ulong(const char *s, int base)	/* accepts 0x.., decimal; exits on error */
{
	char *e;
	unsigned long v = strtoul(s, &e, base ? base : (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) ? 16 : 10);
	if (*s == 0 || *e != 0) {
		fprintf(stderr, "readprobe: not a number: %s\n", s);
		exit(4);
	}
	return v;
}

int main(int argc, char **argv)
{
	const char *device = NULL, *pred_s = NULL, *mode_s = NULL;
	unsigned victim = 0x0884, expect = 0;
	long have_pred = 0, pairs = 1000, separate = 0;
	unsigned pred_reg = 0, pred_len = 1;
	long max_ms = 2000, i, wrong = 0, aborted = 0, queued = 0, a_bad = 0;
	char mode = 't';
	unsigned long pause = 0;
	uint64_t t0;
	int rc = 0;

	for (i = 1; i < argc; i++) {
		if (!strcmp(argv[i], "--device") && i + 1 < argc)
			device = argv[++i];
		else if (!strcmp(argv[i], "--capture") && i + 1 < argc)
			capture_path = argv[++i];
		else if (!strcmp(argv[i], "--pred") && i + 1 < argc)
			pred_s = argv[++i];
		else if (!strcmp(argv[i], "--victim") && i + 1 < argc)
			victim = parse_ulong(argv[++i], 16);
		else if (!strcmp(argv[i], "--expect") && i + 1 < argc)
			expect = parse_ulong(argv[++i], 0);
		else if (!strcmp(argv[i], "--mode") && i + 1 < argc)
			mode_s = argv[++i];
		else if (!strcmp(argv[i], "--pairs") && i + 1 < argc)
			pairs = parse_ulong(argv[++i], 10);
		else if (!strcmp(argv[i], "--max-ms") && i + 1 < argc)
			max_ms = parse_ulong(argv[++i], 10);
		else if (!strcmp(argv[i], "--separate-buffers"))
			separate = 1;
		else {
			fprintf(stderr, "readprobe: unknown or incomplete argument: %s\n", argv[i]);
			return 4;
		}
	}
	if (!device || !mode_s || !victim) {
		fprintf(stderr, "readprobe: --device, --victim and --mode are needed\n");
		return 4;
	}
	if (pred_s && strcmp(pred_s, "none")) {
		char *colon = strchr(pred_s, ':');
		if (!colon) {
			fprintf(stderr, "readprobe: --pred is REG:LEN or none\n");
			return 4;
		}
		*colon = 0;
		pred_reg = parse_ulong(pred_s, 16);
		pred_len = parse_ulong(colon + 1, 10);
		have_pred = (pred_len >= 1 && pred_len <= 4);
		if (!have_pred) {
			fprintf(stderr, "readprobe: the predecessor reads 1 to 4 bytes\n");
			return 4;
		}
	}
	mode = mode_s[0];
	if (mode != 'q' && mode != 't' && mode != 'w') {
		fprintf(stderr, "readprobe: --mode is q, t<MICROSECONDS> or w<MICROSECONDS>\n");
		return 4;
	}
	pause = mode_s[1] ? parse_ulong(mode_s + 1, 10) : 0;
	if (refused(victim) || (have_pred && refused(pred_reg))) {
		fprintf(stderr, "readprobe: the eFuse/EEPROM registers are not read by this tool\n");
		return 4;
	}

	fd = open(device, O_RDWR);
	if (fd < 0) {
		perror("readprobe: open device");
		return 4;
	}
	signal(SIGALRM, on_alarm);
	if (gate_hit()) {				/* from now on; a channel change going on: hands off */
		rc = 3;
		i = 0;
		goto out;
	}
	t0 = now_us();
	for (i = 0; i < pairs && (long)(now_us() - t0) < max_ms * 1000; i++) {
		struct req *a = NULL, *b = NULL, *x;
		int through = 0;

		if (gate_hit()) {
			rc = 3;
			break;
		}
		alarm(REAP_TIMEOUT_S);
		if (have_pred) {
			if (submit(&ra, pred_reg, pred_len, NULL) < 0) {
				perror("readprobe: submit predecessor");
				aborted++;
				rc = 4;
				break;
			}
			a = &ra;
			if (mode == 'q') {
				;
			} else if (mode == 't') {
				spin_us(pause);
				while ((x = reap(0)) != NULL)
					if (x == a)
						through = 1;
			} else {
				while (!through) {
					x = reap(0);
					if (x == a)
						through = 1;
				}
				spin_us(pause);
			}
		}
		if (submit(&rb, victim, VICTIM_LEN, (through && !separate) ? ra.buf : NULL) < 0) {
			perror("readprobe: submit victim");
			aborted++;
			rc = 4;
			break;
		}
		b = &rb;
		if (a && !through)
			queued++;
		wait_all();
		alarm(0);
		if (gate_hit()) {			/* a channel change began while the pair was in flight */
			aborted++;
			rc = 3;
			break;
		}
		if (!ok(b)) {
			wrong++;
			a_bad++;
			printf("bad   i=%ld status=%d length=%d\n", i, b->urb.status, b->urb.actual_length);
		} else if (value(b) != expect) {
			wrong++;
			printf("wrong i=%ld got=0x%08lx expected=0x%08lx pred=%s mode=%s%s\n", i, (unsigned long)value(b),
			       (unsigned long)expect, have_pred ? "yes" : "none", mode_s,
			       (!through && have_pred) ? " (victim queued)" : "");
		}
		if (a && !ok(a))
			a_bad++;
	}
	alarm(0);
	while (npending > 0) {			/* nothing may stay in flight */
		ioctl(fd, USBDEVFS_DISCARDURB, &pending[0]->urb);
		if (!reap(1))
			break;
	}
out:
	printf("readprobe pred=%04x:%u%s mode=%s victim=%04x pairs=%ld wrong=%ld aborted=%ld queued=%ld pred-not-ok=%ld rc=%d\n",
	       have_pred ? pred_reg : 0, have_pred ? pred_len : 0, have_pred ? "" : "|none", mode_s, victim,
	       i, wrong, aborted, queued, a_bad, rc);
	close(fd);
	return rc;
}
