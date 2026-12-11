// ESP32 sniffer for the wedge investigation of the RTL8188CUS stick.
//
// Question it answers: while the stick is wedged, do its frames reach the air,
// and do the access points answer? The USB capture on the Pi cannot tell: it
// has no frame types, and the driver reports every frame as acknowledged for
// this chip. A second receiver on the AP's channel can.
//
// What it does: promiscuous mode on the channel of the WiFi network it joins
// (the stick's AP), and one line per frame that involves the stick or its AP,
// plus one summary line per second. Four counts in the summary decide a wedge:
//   from_stick    frames with the stick as transmitter seen on the air
//   ack_to_stick  ACKs addressed to the stick: somebody heard the stick
//   to_stick      frames addressed to the stick: the AP answered
//   ack_to_ap     ACKs addressed to the AP: the stick heard the AP
// In a wedge with 0 unicast frames at the host, from_stick = 0 means the
// stick does not transmit (usefully); from_stick > 0 and ack_to_stick > 0 and
// to_stick > 0 means it transmits and is answered and drops the answer.
//
// Privacy: only frames that have the stick's or the AP's address as receiver or
// transmitter are logged; other traffic on the channel is counted, not recorded.
//
// Output: the same lines on the serial port (115200) and, if a collector is
// set, as UDP datagrams to it (tools/snifferd.py on the Pi). Configuration
// over the serial port, kept in NVS:
//   stick=aa:bb:cc:dd:ee:ff   the stick's MAC address
//   ap=aa:bb:cc:dd:ee:ff      the AP's BSSID
//   coll=192.168.2.200:5511   collector (ip:port); coll= switches it off
//   show                      print the configuration
//   reboot
// WiFi credentials come from include/secrets.h (gitignored).
//
// Status: written 2026-11-30, NOT yet built or tested (the agent may not run
// the toolchain). Build and test on homesever before asking the user to plug
// the board in near the router.

#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <esp_wifi.h>

// WiFi credentials are optional: without them the board only sniffs (fixed
// channel 11) and prints to the serial port.
#if __has_include("secrets.h")
#include "secrets.h"
#endif
#ifndef WIFI_SSID
#define WIFI_SSID ""
#endif
#ifndef WIFI_PASS
#define WIFI_PASS ""
#endif

typedef struct {
    uint8_t fc[2];        // frame control
    uint8_t addr[26];     // bytes 4.. of the header (after frame control and duration): addr1, addr2, addr3, seq, addr4
    int8_t rssi;
    uint8_t channel;
    uint8_t type;         // wifi_promiscuous_pkt_type_t: 0 mgmt, 1 ctrl, 2 data
    uint16_t len;         // header bytes captured (at most 30)
    uint16_t sig_len;     // length of the whole frame
} Item;

static const size_t RING_LEN = 512;
static const unsigned MAX_DATA_LINES_PER_S = 20;

static QueueHandle_t ring;
static uint8_t stick[6], ap[6];
static bool have_stick = false, have_ap = false;
static IPAddress coll_ip;
static uint16_t coll_port = 0;
static WiFiUDP udp;
static Preferences prefs;
static String input;
static uint32_t dropped = 0;

static void IRAM_ATTR on_frame(void *buf, wifi_promiscuous_pkt_type_t type) {
    const wifi_promiscuous_pkt_t *pkt = (const wifi_promiscuous_pkt_t *)buf;
    if (!ring) return;
    Item it;
    uint16_t n = pkt->rx_ctrl.sig_len;
    if (n > 30) n = 30;
    it.fc[0] = n > 0 ? pkt->payload[0] : 0;
    it.fc[1] = n > 1 ? pkt->payload[1] : 0;
    uint16_t m = n > 4 ? n - 4 : 0;     // skip frame control (2) and duration (2)
    memcpy(it.addr, pkt->payload + 4, m);
    if (m < sizeof(it.addr)) memset(it.addr + m, 0, sizeof(it.addr) - m);
    it.rssi = pkt->rx_ctrl.rssi;
    it.channel = pkt->rx_ctrl.channel;
    it.type = (uint8_t)type;
    it.len = n;
    it.sig_len = pkt->rx_ctrl.sig_len;
    if (xQueueSendFromISR(ring, &it, 0) != pdTRUE) dropped++;
}

static void emit(const String &line) {
    Serial.println(line);
    if (coll_port) {
        udp.beginPacket(coll_ip, coll_port);
        udp.write((const uint8_t *)line.c_str(), line.length());
        udp.endPacket();
    }
}

static String mac_str(const uint8_t *m) {
    char s[18];
    snprintf(s, sizeof(s), "%02x:%02x:%02x:%02x:%02x:%02x", m[0], m[1], m[2], m[3], m[4], m[5]);
    return String(s);
}

static bool eq(const uint8_t *a, const uint8_t *b) { return memcmp(a, b, 6) == 0; }

static bool is_broadcast(const uint8_t *m) {
    return m[0] == 0xff && m[1] == 0xff && m[2] == 0xff && m[3] == 0xff && m[4] == 0xff && m[5] == 0xff;
}

// "stick", "ap", "bc" or the address, so that the log stays readable and short.
static String role(const uint8_t *m) {
    if (have_stick && eq(m, stick)) return "stick";
    if (have_ap && eq(m, ap)) return "ap";
    if (is_broadcast(m)) return "bc";
    return mac_str(m);
}

static bool parse_mac(const String &s, uint8_t out[6]) {
    return sscanf(s.c_str(), "%2hhx:%2hhx:%2hhx:%2hhx:%2hhx:%2hhx", &out[0], &out[1], &out[2],
                  &out[3], &out[4], &out[5]) == 6;
}

static uint32_t sec_start = 0;
static uint32_t mgmt_n = 0, data_n = 0, ctrl_n = 0, bcn_n = 0;
static uint32_t from_stick = 0, to_stick = 0, ack_to_stick = 0, ack_to_ap = 0;
static unsigned data_lines = 0;
static int last_ap_rssi = 0, last_stick_rssi = 0;

static void handle(const Item &it) {
    if (it.len < 1) return;
    const uint8_t type = (it.fc[0] & 0x0c) >> 2;
    const uint8_t sub = it.fc[0] >> 4;
    if (type == 1) {                        // control frames: ACK has a 10-byte header, the receiver only
        ctrl_n++;
        if (sub == 13 && it.len >= 10) {
            const uint8_t *ra = it.addr;
            if (have_stick && eq(ra, stick)) ack_to_stick++;
            if (have_ap && eq(ra, ap)) ack_to_ap++;
        }
        return;
    }
    if (it.len < 22) return;
    const uint8_t *a1 = it.addr, *a2 = it.addr + 6, *a3 = it.addr + 12;
    const uint16_t seq = (it.len >= 24) ? (it.addr[18] | (it.addr[19] << 8)) & 0xfff : 0;
    const bool from = have_stick && eq(a2, stick);
    const bool to = have_stick && eq(a1, stick);
    uint32_t ms = millis();
    char head[48];
    if (type == 0) {                        // management
        mgmt_n++;
        if (have_ap && eq(a2, ap) && sub == 8) { bcn_n++; last_ap_rssi = it.rssi; }
        if (from) { from_stick++; last_stick_rssi = it.rssi; }
        if (to) to_stick++;
        const bool ap_deauth = have_ap && eq(a2, ap) && (sub == 0xc || sub == 0xa);
        if (from || to || ap_deauth) {
            snprintf(head, sizeof(head), "F %u ch=%u rssi=%d mgmt sub=%u ", ms, it.channel, it.rssi, sub);
            emit(String(head) + "a1=" + role(a1) + " a2=" + role(a2) + " a3=" + role(a3) +
                 " seq=" + String(seq) + " len=" + String(it.sig_len));
        }
    } else if (type == 2) {                 // data
        data_n++;
        if (from) { from_stick++; last_stick_rssi = it.rssi; }
        if (to) to_stick++;
        if ((from || to) && data_lines < MAX_DATA_LINES_PER_S) {
            data_lines++;
            snprintf(head, sizeof(head), "F %u ch=%u rssi=%d data sub=%u ", ms, it.channel, it.rssi, sub);
            emit(String(head) + "a1=" + role(a1) + " a2=" + role(a2) + " a3=" + role(a3) +
                 " seq=" + String(seq) + " len=" + String(it.sig_len));
        }
    } else if (type == 1) {                 // control; ACK is subtype 13, receiver address only
        ctrl_n++;
        if (sub == 13) {
            if (have_stick && eq(a1, stick)) ack_to_stick++;
            if (have_ap && eq(a1, ap)) ack_to_ap++;
        }
    }
}

static void summary() {
    uint32_t ms = millis();
    char line[200];
    snprintf(line, sizeof(line),
             "S %u ch=%u mgmt=%u data=%u ctrl=%u bcn=%u from_stick=%u to_stick=%u ack_to_stick=%u "
             "ack_to_ap=%u rssi_stick=%d rssi_ap=%d dropped=%u",
             ms, (unsigned)WiFi.channel(), mgmt_n, data_n, ctrl_n, bcn_n, from_stick, to_stick,
             ack_to_stick, ack_to_ap, last_stick_rssi, last_ap_rssi, dropped);
    emit(line);
    mgmt_n = data_n = ctrl_n = bcn_n = from_stick = to_stick = ack_to_stick = ack_to_ap = 0;
    data_lines = 0;
    dropped = 0;
}

static void show_config() {
    emit("config stick=" + (have_stick ? mac_str(stick) : String("-")) +
         " ap=" + (have_ap ? mac_str(ap) : String("-")) +
         " coll=" + (coll_port ? coll_ip.toString() + ":" + String(coll_port) : String("-")));
}

static void command(String line) {
    line.trim();
    int eq_at = line.indexOf('=');
    String key = eq_at < 0 ? line : line.substring(0, eq_at);
    String val = eq_at < 0 ? String("") : line.substring(eq_at + 1);
    val.trim();
    uint8_t m[6];
    if (key == "stick" && parse_mac(val, m)) {
        memcpy(stick, m, 6); have_stick = true;
        prefs.putBytes("stick", stick, 6);
        show_config();
    } else if (key == "ap" && parse_mac(val, m)) {
        memcpy(ap, m, 6); have_ap = true;
        prefs.putBytes("ap", ap, 6);
        show_config();
    } else if (key == "coll") {
        int colon = val.indexOf(':');
        IPAddress ip;
        if (val.length() == 0 || val == "-") {
            coll_port = 0; prefs.putUShort("port", 0);
        } else if (colon > 0 && ip.fromString(val.substring(0, colon))) {
            coll_ip = ip; coll_port = (uint16_t)val.substring(colon + 1).toInt();
            { uint8_t b[4] = {coll_ip[0], coll_ip[1], coll_ip[2], coll_ip[3]}; prefs.putBytes("ip", b, 4); } prefs.putUShort("port", coll_port);
        } else {
            emit("config: coll needs ip:port or -");
        }
        show_config();
    } else if (key == "show") {
        show_config();
    } else if (key == "reboot") {
        ESP.restart();
    } else if (line.length()) {
        emit("config: unknown command; stick=, ap=, coll=, show, reboot");
    }
}

void setup() {
    Serial.begin(115200);
    delay(200);
    ring = xQueueCreate(RING_LEN, sizeof(Item));
    prefs.begin("sniffer", false);
    uint8_t ipb[4];
    if (prefs.getBytesLength("stick") == 6) { prefs.getBytes("stick", stick, 6); have_stick = true; }
    if (prefs.getBytesLength("ap") == 6) { prefs.getBytes("ap", ap, 6); have_ap = true; }
    if (prefs.getBytesLength("ip") == 4) {
        prefs.getBytes("ip", ipb, 4);
        coll_ip = IPAddress(ipb[0], ipb[1], ipb[2], ipb[3]);
        coll_port = prefs.getUShort("port", 0);
    }
    emit(String("H sniffer starting, build ") + __DATE__ + " " + __TIME__);
    show_config();

    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);
    WiFi.onEvent([](WiFiEvent_t e) {
        emit(String("H wifi event ") + String((int)e) + " status=" + String((int)WiFi.status()) +
             " ch=" + String((int)WiFi.channel()) + " up=" + String(millis() / 1000));
    });
    if (strlen(WIFI_SSID)) WiFi.begin(WIFI_SSID, WIFI_PASS);

    wifi_promiscuous_filter_t filter;
    filter.filter_mask = WIFI_PROMIS_FILTER_MASK_MGMT | WIFI_PROMIS_FILTER_MASK_DATA |
                         WIFI_PROMIS_FILTER_MASK_CTRL;
    esp_wifi_set_promiscuous_filter(&filter);
    // Control frames also need their own subtype filter, or none arrive (ctrl=0
    // in the first hardware test, 2026-12-11).
    wifi_promiscuous_filter_t cfilter;
    cfilter.filter_mask = WIFI_PROMIS_CTRL_FILTER_MASK_ALL;
    esp_wifi_set_promiscuous_ctrl_filter(&cfilter);
    esp_wifi_set_promiscuous_rx_cb(&on_frame);
    esp_wifi_set_promiscuous(true);
    if (!strlen(WIFI_SSID)) esp_wifi_set_channel(11, WIFI_SECOND_CHAN_NONE);
    sec_start = millis();
}

void loop() {
    Item it;
    unsigned n = 0;
    while (n < 200 && xQueueReceive(ring, &it, 0) == pdTRUE) { handle(it); n++; }
    while (Serial.available()) {
        char c = (char)Serial.read();
        if (c == '\n') { if (input.length()) command(input); input = ""; }
        else if (c != '\r') input += c;
    }
    uint32_t now = millis();
    if (now - sec_start >= 1000) {
        summary();
        sec_start += 1000;
        static uint32_t beats = 0;
        if (++beats % 10 == 0) {
            emit("H up=" + String(now / 1000) + " heap=" + String(ESP.getFreeHeap()) +
                 " wifi=" + String((int)WiFi.status()) + " ch=" + String((int)WiFi.channel()) +
                 " ip=" + (WiFi.status() == WL_CONNECTED ? WiFi.localIP().toString() : String("-")));
        }
    }
    delay(1);
}
