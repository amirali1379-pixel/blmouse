# USB/HID protocol — Bloody W60 Max (planned, evidence-first)

**Status: NO W60 Max protocol facts exist yet.** Nothing below has been
sent to, or received from, a W60 Max. Every opcode, report layout, interface,
report ID, size, usage-page, flag, and response-shape detail in this document
is **sibling-model evidence only**. It must not be treated as a W60 Max
protocol definition.

## 1. Sibling-model evidence only — protocol family examples

| Element | Bloodless V7 sibling-model evidence only | bloody-w95-linux W95 sibling-model evidence only |
|---|---|---|
| interface | 2 | 2 |
| report type | feature report | feature report |
| report ID | `0x07` | `0x07` |
| size | 72 bytes | 64 bytes |
| usage page | `0xFF30` | `0xFF33` |
| read flag | `0x00` | `0x00` |
| write flag | `0x80` | `0x80` |
| device-info opcode | `0x1f` | `0x1f` |
| response shape | echo with data | echo with data |

**Sibling-model evidence only:** dangerous commands described by one
reference include bootloader jump (`07 28 01 … 88 f3` followed by
`07 00`), raw SPI-flash passthrough (`07 21 …`), and unlock
(`07 25 00 00 52 49 18 22 01`). These sequences are not confirmed for
W60 Max and must never be sent as part of this project.

## 2. First-session capture procedure (passive/read-only)

Goal: obtain W60 Max PID, interface, and HID report descriptor through
standard USB enumeration, then preserve a passive vendor identification
exchange. Do not issue HID feature reports, vendor requests, or application
commands as part of enumeration.

Standard enumeration may request device, configuration, interface, endpoint,
and HID report descriptors with standard `GET_DESCRIPTOR` requests. Record
the descriptors returned by the operating system; do not probe vendor
protocol structures.

For a later passive capture, use USBPcap/usbmon with Wireshark while the
official vendor application performs its normal identification workflow.
Capture only; do not inject, replay, or synthesize traffic.

Experiment notes should identify the capture file, SHA-256, host/software
version, and the observed sequence. Distinguish standard enumeration from
application-originated traffic by transfer type and timing.

## 3. From capture to protocol claims (gated)

A W60 Max protocol claim requires an actual W60 Max capture and independent
corroboration. Sibling-model opcode or structure examples above are not
sufficient. Any future device-writing capability is outside this scope and
requires a separate safety review.
