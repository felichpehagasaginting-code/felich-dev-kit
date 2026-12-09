---
name: kit-device
description: Mobile app, IoT, embedded and edge AI work. Use for Android, iOS, Flutter, ESP, MCU, MQTT or LoRa tasks.
---

## Mobile
- Assume bad network: cache, queue writes, define conflict handling.
- Ask permissions at the moment of need; handle denial.
- Test small screens, keyboard overlap, back navigation.

## IoT and edge
- Confirm board, pins, voltage and memory limits before code.
- Non-blocking loops, watchdog, reconnect with backoff, local buffering.
- Unique credentials per device, TLS where supported, signed updates.
- Say clearly what still needs testing on real hardware.
