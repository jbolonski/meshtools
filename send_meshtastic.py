#!/usr/bin/env python3
import argparse
import datetime as dt
import sys
import threading
import time


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Send a direct message to a specific Meshtastic node over USB/serial."
        )
    )
    parser.add_argument(
        "--to",
        required=True,
        help=(
            "Destination node ID (example: !a1b2c3d4). "
            "Use the exact node ID shown by Meshtastic."
        ),
    )
    parser.add_argument(
        "--message",
        help="Message text to send. If omitted, interactive mode starts.",
    )
    parser.add_argument(
        "--port",
        help=(
            "Serial port to use (example: COM4). "
            "If omitted, Meshtastic auto-detects."
        ),
    )
    parser.add_argument(
        "--ack",
        action="store_true",
        help="Request ACK for each sent message.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help=(
            "Seconds to wait for ACK (when --ack is used), or before close "
            "for non-ACK one-shot sends (default: 1.0)."
        ),
    )
    parser.add_argument(
        "--interval",
        type=float,
        help=(
            "Send repeatedly every N seconds. Requires --message. "
            "If omitted, send once or use interactive mode."
        ),
    )
    parser.add_argument(
        "--count",
        type=int,
        default=0,
        help=(
            "Number of messages to send in interval mode (default: 0 = infinite)."
        ),
    )
    parser.add_argument(
        "--timestamp",
        action="store_true",
        help="Prefix each sent message with local timestamp.",
    )
    return parser.parse_args()


def build_interface(port: str | None):
    import meshtastic.serial_interface

    if port:
        return meshtastic.serial_interface.SerialInterface(devPath=port)
    return meshtastic.serial_interface.SerialInterface()


def _packet_id(packet) -> str:
    if isinstance(packet, dict):
        packet_id = packet.get("id")
        return str(packet_id) if packet_id is not None else "unknown"

    packet_id = getattr(packet, "id", None)
    return str(packet_id) if packet_id is not None else "unknown"


def send_one(
    interface,
    destination: str,
    text: str,
    want_ack: bool,
    ack_timeout: float,
) -> None:
    ack_event = threading.Event()
    ack_result = {"status": "pending", "reason": None}

    def onAckNak(packet):
        decoded = packet.get("decoded", {}) if isinstance(packet, dict) else {}
        routing = decoded.get("routing", {}) if isinstance(decoded, dict) else {}
        reason = routing.get("errorReason") if isinstance(routing, dict) else None

        if reason in (None, "NONE"):
            ack_result["status"] = "ack"
        else:
            ack_result["status"] = "nak"
            ack_result["reason"] = reason

        ack_event.set()

    send_kwargs = {
        "text": text,
        "destinationId": destination,
        "wantAck": want_ack,
    }
    if want_ack:
        send_kwargs["onResponse"] = onAckNak

    sent_packet = interface.sendText(**send_kwargs)
    packet_id = _packet_id(sent_packet)
    print(f"Sent to {destination}: {text} (packet id: {packet_id})")

    if not want_ack:
        return

    wait_seconds = max(0.0, ack_timeout)
    if ack_event.wait(wait_seconds):
        if ack_result["status"] == "ack":
            print(f"ACK received for packet {packet_id}.")
        else:
            reason = ack_result.get("reason") or "UNKNOWN"
            print(f"NAK received for packet {packet_id}: {reason}")
    else:
        print(f"ACK timeout after {wait_seconds:.1f}s for packet {packet_id}.")


def maybe_add_timestamp(text: str, enabled: bool) -> str:
    if not enabled:
        return text

    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"[{stamp}] {text}"


def interactive_loop(interface, destination: str, want_ack: bool, ack_timeout: float) -> None:
    print(f"Connected. Sending to destination {destination}.")
    print("Type your message and press Enter.")
    print("Commands: /quit to exit")

    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return

        if not text:
            continue
        if text.lower() in {"/quit", "quit", "exit"}:
            print("Exiting.")
            return

        send_one(interface, destination, text, want_ack, ack_timeout)


def main() -> int:
    args = parse_args()

    if args.interval is not None and args.interval <= 0:
        print("--interval must be greater than 0.", file=sys.stderr)
        return 2

    if args.count < 0:
        print("--count must be 0 or greater.", file=sys.stderr)
        return 2

    if args.interval is not None and not args.message:
        print("--interval requires --message.", file=sys.stderr)
        return 2

    try:
        interface = build_interface(args.port)
    except Exception as exc:
        print(f"Failed to connect to Meshtastic radio: {exc}", file=sys.stderr)
        return 1

    try:
        if args.message:
            if args.interval is None:
                one_text = maybe_add_timestamp(args.message, args.timestamp)
                send_one(interface, args.to, one_text, args.ack, args.timeout)
                if not args.ack:
                    time.sleep(max(0.0, args.timeout))
            else:
                print(
                    f"Interval mode enabled: every {args.interval}s "
                    f"to {args.to}"
                )
                sent = 0
                while True:
                    text = maybe_add_timestamp(args.message, args.timestamp)
                    send_one(interface, args.to, text, args.ack, args.timeout)
                    sent += 1

                    if args.count > 0 and sent >= args.count:
                        print(f"Completed interval sends: {sent}")
                        break

                    time.sleep(args.interval)
        else:
            interactive_loop(interface, args.to, args.ack, args.timeout)
    except Exception as exc:
        print(f"Send failed: {exc}", file=sys.stderr)
        return 2
    finally:
        try:
            interface.close()
        except Exception:
            pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
