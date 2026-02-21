# Meshtastic Serial Tools

Small Python command-line utilities for:

- Sending direct Meshtastic messages over USB/serial
- Listing available serial devices/ports
- Listing nodes from the connected Meshtastic node database

## Requirements

- Python 3.10+
- A Meshtastic radio connected via USB (for Meshtastic commands)

Install dependencies:

```bash
pip install -r requirements.txt
```

## Included Scripts

- `send_meshtastic.py` - Send direct messages to a specific node
- `list_serial_devices.py` - List serial ports/devices on your machine
- `list_meshtastic_nodes.py` - List nodes known by a connected Meshtastic radio

## send_meshtastic.py

### Basic Usage

One-shot send:

```bash
python send_meshtastic.py --to !a1b2c3d4 --message "hello from node"
```

Interactive mode:

```bash
python send_meshtastic.py --to !a1b2c3d4
```

Specify serial port:

```bash
python send_meshtastic.py --port COM4 --to !a1b2c3d4 --message "test"
```

### ACK / Delivery Status

Request ACK:

```bash
python send_meshtastic.py --to !a1b2c3d4 --message "ping" --ack --timeout 8
```

When `--ack` is used, output will show one of:

- `ACK received for packet ...`
- `NAK received for packet ...: <reason>`
- `ACK timeout after ...s for packet ...`

### Timestamp + Interval Sending

Send a timestamped message every 30 seconds (runs forever):

```bash
python send_meshtastic.py --to !a1b2c3d4 --message "heartbeat" --timestamp --interval 30
```

Send a timestamped message every 10 seconds, 5 times:

```bash
python send_meshtastic.py --to !a1b2c3d4 --message "ping" --timestamp --interval 10 --count 5
```

Relevant options:

- `--interval <seconds>`: repeat send at this interval (requires `--message`)
- `--count <n>`: number of sends in interval mode (`0` means infinite)
- `--timestamp`: prefix message with local timestamp
- `--timeout <seconds>`: ACK wait time when `--ack` is enabled

## list_serial_devices.py

List serial devices:

```bash
python list_serial_devices.py
```

Verbose metadata:

```bash
python list_serial_devices.py --verbose
```

## list_meshtastic_nodes.py

List nodes known by the connected device:

```bash
python list_meshtastic_nodes.py
```

Use a specific serial port:

```bash
python list_meshtastic_nodes.py --port COM4
```

Show additional metadata:

```bash
python list_meshtastic_nodes.py --verbose
```

## Notes

- Use exact node IDs (example: `!a1b2c3d4`).
- If `--port` is omitted, Meshtastic auto-detection is used.
- If unsure which port to use, run `python list_serial_devices.py --verbose` first.
