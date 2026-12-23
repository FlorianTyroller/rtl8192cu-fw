# ESP32 sniffer for the wedge investigation

**Dec 23, 2026.** The [linux-wireless report](../../analysis/upstream.md)
uses host USB captures. We still need an over-the-air baseline next to
the adapter and a capture during an outage. Confirm the AP channel and
configured addresses before using the board in the field.

**Last bench test (2026-12-11): built, flashed and run on a classic ESP32
(ESP32-D0WD-V3, 4 MB) on homesever's rear USB port, without WiFi
credentials (fixed channel 11, serial output only).** The first hardware
run found three bugs, fixed in the same commit series: two compile errors,
no control frames (the control subtype filter was never set), and every
address read two bytes off (the copy started at the duration field). After
the fixes, at homesever (far from the AP): the AP's beacons 7-10/s at about
-84 dBm, ACKs to the AP 4-53/s, single ACKs to the stick, nothing from the
stick itself (too far). stick= and ap= are stored in the board's flash
(NVS), not in the repo. Not done yet: a serial collector on the Pi, a
baseline next to the stick, a test of the UDP path.

## The question

While the stick is wedged, do its frames reach the air, and do the access
points answer? The [Dec 19 USB trace](../../analysis/wedge.md#dec-23-recount)
shows what the host handed to the adapter and what came back over USB.
It cannot establish which frames went out over the air or which got an
ACK. A second receiver on the AP's channel can look for both.

## What it does

A classic ESP32 devkit (`esp32dev`) in promiscuous mode on the channel of the
WiFi network it joins — the network of the stick's AP. It logs only frames
that have the stick's or the AP's address as receiver or transmitter, other
traffic on the channel is counted only. Every line goes to the serial port
and, if a collector is set, as one UDP datagram to it.

| line | content |
|------|---------|
| `F ...` | one frame that involves the stick, or a deauth/disassoc sent by the AP: channel, RSSI, mgmt/data, subtype, the three addresses as `stick`/`ap`/`bc`/address, sequence number, length |
| `S ...` | per second: frames on the channel by type, beacons from the AP, and `from_stick`, `to_stick`, `ack_to_stick`, `ack_to_ap`, the last RSSI seen from the stick and from the AP, dropped frames |
| `H ...` | every 10 s: uptime, free heap, WiFi state, channel, address; and on WiFi events |

How the four counts read a wedge in which the host receives no unicast frame:

| from_stick | ack_to_stick | to_stick | ack_to_ap | reading |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | the stick's frames do not reach the air (TX side), or the sniffer is deaf — check that `bcn` counts and that a healthy stick was seen before |
| > 0 | 0 | 0 | 0 | on the air, nobody hears them |
| > 0 | > 0 | 0 | 0 | the AP hears the stick but does not answer |
| > 0 | > 0 | > 0 | 0 | the AP answers and the stick does not acknowledge: RX side |

While the stick is associated and healthy, expect `from_stick` and `to_stick`
in the same order of magnitude and `ack_to_stick` close to `from_stick`
(unicast frames only). Collect a healthy baseline first.

## Proposed UDP setup

This procedure adds WiFi credentials and a collector. The Dec 11 bench
test used serial output only. Run these commands from `tools/esp32-sniffer/`
if the UDP option is selected.

```
cp include/secrets.example.h include/secrets.h      # home WiFi credentials; gitignored
~/.venvs/pio/bin/pio run -e esp32dev                 # build
~/.venvs/pio/bin/pio run -e esp32dev -t upload       # flash, rear USB port of homesever
~/.venvs/pio/bin/pio device monitor -b 115200        # configure:
    stick=<the stick's MAC>                          #   on the Pi: cat /sys/class/net/wlan0/address
    ap=<the AP's BSSID>                              #   on the Pi: iw dev wlan0 link | head -1
    coll=<the Pi's Ethernet address>:5511
```

Test on homesever: start `python3 -I ../snifferd.py --bind 0.0.0.0 --dir /tmp/sniffer-test`
there, watch the log for `H` and `S` lines, sensible channel and `bcn` count.
Then start the collector on the Pi as a unit named `wifi-snifferd` (not
`wedge-*`: the hourly check stays out of the way of any `wedge-*` unit):

```
sudo python3 -I /home/florian/wedge-tools/snifferd.py &   # try it by hand first
```

and ask the user to plug the board into a USB charger near the adapter
for a healthy baseline. Leave the Pi's shared USB supply unchanged.
Confirm the board can see both the stick and the AP before interpreting
an outage capture.

Limits: one channel (the AP's), 2.4 GHz, frames up to 28 bytes of header, no
retransmission flags. It cannot see a frame that neither the stick nor the AP
addresses to each other, and an ACK says "heard by *somebody*" only when its
receiver address is the AP's or the stick's.
