# pretty-sysstat

CLI tool that shows system resource usage in a pretty table.

## Install

```bash
pip install -e .
```

## Usage

```bash
# One-shot table
pretty-sysstat

# Watch mode (Ctrl+C to exit)
pretty-sysstat --watch

# JSON output
pretty-sysstat --json

# Custom interval and disk path
pretty-sysstat -i 2.0 --disk-path /home
```

## What it shows

| Resource | Details |
|----------|---------|
| CPU | Usage %, load average (1/5/15 min) |
| Memory | Used / total with percentage |
| Disk | Used / total for specified path |
| Network | RX/TX bytes per second |
