# USB/HID protocol — Bloody W60 Max (planned, evidence-first)

**Status: NO W60 Max protocol facts exist yet.** Nothing below has been
sent to, or received from, a W60 Max. This page records (a) what sibling
models prove about the protocol family, and (b) the exact read-only
capture procedure we will follow — so the first hardware session
produces evidence, not experiments.

## 1. Protocol family shape (sibling evidence only)

| Element | Bloodless (V7 family) | bloody-w95-linux (W95 Max) |
|---|---|---|
| interface | 2 | 2 |
| report type | feature report | feature report |
| report ID | `0x07` | `0x07` |
| size | 72 bytes | 64 bytes |
| usage page | `0xFF30` | `0xFF33` (usage = model ID `0x0578`) |
| read flag | `0x00` | `0x00` |
| write flag | `0x80` | `0x80` |
| device info | opcode `0x1f` | opcode `0x1f` → model + fw version |
| response | echo of request with data | echo of request with data |

Dangerous sibling-model commands (blacklisted in our design regardless
of model): bootloader jump (`07 28 01 … 88 f3` + `07 00`), raw SPI-flash
passthrough (`07 21 …`), unlock (`07 25 00 00 52 49 18 22 01`).

## 2. First-session capture procedure (read-only)

Goal: obtain W60 Max PID, interface, report descriptor, and one vendor
identification exchange — without writing a single byte to the device.

Linux (preferred; matches the Bloodless capture workflow):

```bash
# 1. PID (zero risk)
lsusb | grep -i 09da:

# 2. report descriptors (read-only dump)
usbhid-dump -i 2 -e   # vendor interface descriptors

# 3. passive command capture while the vendor app identifies the mouse:
sudo modprobe usbmon
sudo wireshark &   # capture on the mouse's bus; filter usb.device_address
```

Windows alternative: USBPcap + Wireshark, same one-setting-at-a-time rule.

Experiment discipline (from both MIT projects):

1. baseline capture → 2. change ONE setting in vendor app → 3. capture
   again → 4. restore setting → 5. diff captures. Only the bytes that
   consistently track the one change are protocol evidence.
2. Enumeration traffic is separated from application commands by
   timestamp and transfer type (control vs interrupt).
3. Everything is exported as pcap + a per-experiment notes file under
   `captures/` with SHA-256 of each pcap.

## 3. From capture to commands (gated)

A W60 Max command implementation only happens after: PID + model ID
captured; report descriptor parsed; at least one identification
request/response pair decoded; the request is read-only (opcode `1f`
family); and the echo-response pattern confirmed. Write commands stay
out of scope until a separate safety review passes (handoff §10).
