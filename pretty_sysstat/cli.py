#!/usr/bin/env python3
"""Pretty system resource usage CLI tool."""
import time
import argparse
import psutil
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich import box


def bytes_human(n: float) -> str:
    for u in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if abs(n) < 1024.0:
            return f"{n:,.1f} {u}"
        n /= 1024.0
    return f"{n:,.1f} EB"


def pct_bar(p: float) -> str:
    blocks = int(round(p / 10))
    return "█" * blocks + "░" * (10 - blocks)


def sample_net():
    c = psutil.net_io_counters(pernic=False)
    return c.bytes_recv, c.bytes_sent


def build_table(interval: float, disk_path: str, prev_net=None):
    cpu_pct = psutil.cpu_percent(interval=None)
    try:
        load1, load5, load15 = psutil.getloadavg()
    except (AttributeError, OSError):
        load1 = load5 = load15 = 0.0

    vm = psutil.virtual_memory()
    du = psutil.disk_usage(disk_path)

    r1, s1 = sample_net()
    if prev_net:
        r0, s0, t0 = prev_net
        dt = time.monotonic() - t0
        rx_s = (r1 - r0) / dt if dt > 0 else 0
        tx_s = (s1 - s0) / dt if dt > 0 else 0
    else:
        rx_s = tx_s = 0.0

    table = Table(title="System Resource Usage", box=box.SIMPLE_HEAVY)
    table.add_column("Resource", style="bold")
    table.add_column("Value", justify="right")
    table.add_column("Details")

    table.add_row("CPU", f"{cpu_pct:.1f}%",
                  f"{pct_bar(cpu_pct)}  load {load1:.2f} {load5:.2f} {load15:.2f}")
    table.add_row("Memory", f"{vm.percent:.1f}%",
                  f"{pct_bar(vm.percent)}  {bytes_human(vm.used)} / {bytes_human(vm.total)}")
    table.add_row(f"Disk ({disk_path})", f"{du.percent:.1f}%",
                  f"{pct_bar(du.percent)}  {bytes_human(du.used)} / {bytes_human(du.total)}")
    table.add_row("Network", "",
                  f"rx {bytes_human(rx_s)}/s   tx {bytes_human(tx_s)}/s")

    return table, (r1, s1, time.monotonic())


def main():
    ap = argparse.ArgumentParser(description="Pretty system resource usage table")
    ap.add_argument("-i", "--interval", type=float, default=1.0,
                    help="Refresh interval in seconds (default: 1.0)")
    ap.add_argument("--disk-path", default="/", help="Disk path to report (default: /)")
    ap.add_argument("--no-color", action="store_true", help="Disable color output")
    ap.add_argument("-w", "--watch", action="store_true",
                    help="Continuously refresh (press Ctrl+C to exit)")
    ap.add_argument("--json", action="store_true", help="Output as JSON")
    args = ap.parse_args()

    if args.json:
        import json as _json
        cpu_pct = psutil.cpu_percent(interval=args.interval)
        vm = psutil.virtual_memory()
        du = psutil.disk_usage(args.disk_path)
        try:
            load1, load5, load15 = psutil.getloadavg()
        except (AttributeError, OSError):
            load1 = load5 = load15 = 0.0
        print(_json.dumps({
            "cpu": {"percent": cpu_pct, "load": [load1, load5, load15]},
            "memory": {"percent": vm.percent, "used": vm.used, "total": vm.total},
            "disk": {"percent": du.percent, "used": du.used, "total": du.total, "path": args.disk_path},
        }, indent=2))
        return

    console = Console(color_system=None if args.no_color else "auto")
    psutil.cpu_percent()  # prime the counter

    if args.watch:
        prev_net = None
        try:
            with Live(console=console, refresh_per_second=2) as live:
                while True:
                    tbl, prev_net = build_table(args.interval, args.disk_path, prev_net)
                    live.update(tbl)
                    time.sleep(args.interval)
        except KeyboardInterrupt:
            pass
    else:
        time.sleep(args.interval)
        tbl, _ = build_table(args.interval, args.disk_path)
        console.print(tbl)


if __name__ == "__main__":
    main()
