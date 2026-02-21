#!/usr/bin/env python3
import argparse

from serial.tools import list_ports


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List devices available on serial ports."
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show extended device metadata when available.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ports = sorted(list_ports.comports(), key=lambda port: port.device)

    if not ports:
        print("No serial devices found.")
        return 0

    print(f"Found {len(ports)} serial device(s):")
    for index, port in enumerate(ports, start=1):
        description = port.description if port.description else "Unknown device"
        print(f"{index}. {port.device} - {description}")

        if args.verbose:
            if port.manufacturer:
                print(f"   Manufacturer: {port.manufacturer}")
            if port.product:
                print(f"   Product: {port.product}")
            if port.serial_number:
                print(f"   Serial Number: {port.serial_number}")
            if port.vid is not None and port.pid is not None:
                print(f"   VID:PID: {port.vid:04X}:{port.pid:04X}")
            if port.hwid:
                print(f"   HWID: {port.hwid}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
