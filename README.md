# portlens

A readable wrapper around `ss` — which process is using port 8080?

Instead of a wall of columns, portlens runs `ss -H -tunap`, parses the
output, and shows a clean table: port, state, process, PID, local address.

---

## Quick start

### 1. Install the requirements

portlens needs `ss` — part of `iproute2`:

    sudo apt install iproute2

That's it — no other dependencies.

### 2. Run it

    python3 portlens.py

### 3. What you'll see

    PORT   STATE   PROCESS           PID    LOCAL
    --------------------------------------------------------
      25   LISTEN  master           2452   0.0.0.0:25
      53   LISTEN  dnsmasq          1899   10.0.3.1:53
     817   LISTEN  portmaster-core   800   127.0.0.1:817
    7070   LISTEN  anydesk           725   0.0.0.0:7070
    9050   LISTEN  tor              1863   127.0.0.1:9050

    5 connection(s)

---

## How to use it

### Default — LISTEN only (servers waiting)

    python3 portlens.py

Shows every process listening on a port — the "which process is on
port 8080?" question.

### --all — every connection state

    python3 portlens.py --all

Shows LISTEN, ESTAB, TIME-WAIT, UNCONN — every socket the machine has open.
Lots of rows — useful for "what is my machine connected to right now?"

### The port → process question

To find what is using a specific port:

    python3 portlens.py | grep 8080

The table is sorted by port — the entry you want is easy to find.

---

## How to read the output

| Column | What it means |
|---|---|
| PORT | the port number — sorted low to high |
| STATE | LISTEN = server waiting, ESTAB = active connection, TIME-WAIT = closing, UNCONN = UDP unconnected |
| PROCESS | the process name — from `ss -p` |
| PID | the process ID |
| LOCAL | the full local address:port (IPv4 or IPv6) |

---

## The sudo thing

Without sudo, `ss -p` cannot see the process for root-owned sockets — you
will see `-` in the PROCESS/PID columns for those.

The tool handles this two ways:

    if sudo is available:  tries "sudo -n ss"  — gets all process names
    if sudo fails:         falls back to plain "ss"  — partial names

    sudo -n  =  non-interactive  —  if a password is required, it fails
                instead of prompting. That is what lets the fallback work.

If you want all process names — run this once first:

    sudo -v

That caches the sudo credentials for ~15 minutes — then `python3 portlens.py`
gets full names with no prompt.

Or run the whole thing with sudo:

    sudo python3 portlens.py

---

## What it wraps

The raw command:

    ss -H -tunap

- -H  — no header line (the parse skips the header)
- -t  — TCP
- -u  — UDP
- -n  — numeric (no hostname lookup — fast)
- -a  — all states
- -p  — show the process (needs sudo for root-owned)

portlens parses the columns with two regexes — the LINE regex for the
7 fields, the PROC regex for the users:(("name",pid=N,fd=N)) part — and
displays the result.

---

## The two regexes

LINE — the whole line:

    ^(?P<netid>\S+)\s+(?P<state>\S+)\s+(?P<recvq>\d+)\s+(?P<sendq>\d+)
    \s+(?P<local>\S+)\s+(?P<peer>\S+)\s+(?P<process>.*)$

PROC — the process block:

    \("(?P<name>[^"]+)",pid=(?P<pid>\d+)

The `.*` for `process` — not `.+` — because the process column can be
empty (root-owned sockets without sudo).

---

## Requirements

- `ss` — the tool portlens wraps

    sudo apt install iproute2

- Python 3
- No pip packages — stdlib only (re, subprocess, shutil, os, sys)

---

## Troubleshooting

ERROR: ss not found

    sudo apt install iproute2

All processes show -

    Run "sudo -v" first — caches sudo credentials.
    Or run "sudo python3 portlens.py".
    Without sudo, ss -p cannot see root-owned processes.

ss failed (exit 1)

    sudo -n failed — a password is required.
    Run "sudo -v" first, then run portlens again.

No connections found

    No LISTEN sockets — unusual. Try --all to see all states.

---

## What I learned

- ss output is columns — split with re, not str.split (the last column
  can contain spaces)
- The process column can be empty for root-owned sockets — .* not .+
- The process block is nested: users:(("name",pid=N,fd=N)) — a second
  regex extracts it
- The port is at the end of the local address — split(":")[-1] works
  for IPv4 and IPv6
- sudo -n is non-interactive — fails instead of prompting, which is what
  lets a fallback work
- Without sudo, ss -p shows - for root-owned processes — expected
