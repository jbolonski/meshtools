#!/usr/bin/env python3
import argparse
import datetime as dt
import sys
import time


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List nodes from a connected Meshtastic device node database."
    )
    parser.add_argument(
        "--port",
        help="Serial port to use (example: COM4). If omitted, Meshtastic auto-detects.",
    )
    parser.add_argument(
        "--wait",
        type=float,
        default=2.0,
        help="Seconds to wait for node info sync before listing (default: 2.0).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show additional node metadata.",
    )
    return parser.parse_args()


def build_interface(port: str | None):
    import meshtastic.serial_interface

    if port:
        return meshtastic.serial_interface.SerialInterface(devPath=port)
    return meshtastic.serial_interface.SerialInterface()


def format_last_heard(epoch_seconds: int | None) -> str:
    if not epoch_seconds:
        return "unknown"
    try:
        when = dt.datetime.fromtimestamp(epoch_seconds)
        return when.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(epoch_seconds)


def main() -> int:
    args = parse_args()

    try:
        interface = build_interface(args.port)
    except Exception as exc:
        print(f"Failed to connect to Meshtastic radio: {exc}", file=sys.stderr)
        return 1

    try:
        time.sleep(max(0.0, args.wait))
        nodes = interface.nodes or {}

        if not nodes:
            print("No nodes found in device database.")
            return 0

        sorted_nodes = sorted(nodes.items(), key=lambda item: item[0])
        print(f"Found {len(sorted_nodes)} node(s):")

        for index, (node_id, node_data) in enumerate(sorted_nodes, start=1):
            user = node_data.get("user", {}) if isinstance(node_data, dict) else {}
            short_name = user.get("shortName") or "?"
            long_name = user.get("longName") or "Unknown"
            hardware_model = user.get("hwModel") or "?"
            last_heard = node_data.get("lastHeard") if isinstance(node_data, dict) else None
            snr = node_data.get("snr") if isinstance(node_data, dict) else None

            print(f"{index}. {node_id} - {long_name} ({short_name})")
            if args.verbose:
                print(f"   HW Model: {hardware_model}")
                print(f"   Last Heard: {format_last_heard(last_heard)}")
                if snr is not None:
                    print(f"   SNR: {snr}")

                position = node_data.get("position", {}) if isinstance(node_data, dict) else {}
                if position:
                    lat = position.get("latitude")
                    lon = position.get("longitude")
                    alt = position.get("altitude")
                    if lat is not None and lon is not None:
                        print(f"   Position: {lat}, {lon}")
                    if alt is not None:
                        print(f"   Altitude: {alt}")

        return 0
    finally:
        try:
            interface.close()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
