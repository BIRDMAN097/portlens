#!/usr/bin/env python3
import re
import subprocess
import pyfiglet
import sys
import shutil

comp = re.compile(r'^(?P<netid>\S+)\s+'
                  r'(?P<state>\S+)\s+'
                  r'(?P<recvq>\S+)\s+'
                  r'(?P<send>\S+)\s+'
                  r'(?P<local>\S+)\s+'
                  r'(?P<peer>\S+)\s+'
                  r'(?P<process>.*)$')

proc = re.compile(r'\("(?P<name>[^"]+)",pid=(?P<pid>\d+)')

def banner ():
    title = pyfiglet.figlet_format('PORTLENS', font='slant')
    print(title.rstrip())
    print('\n       NETWORK PORTS INSPECTOR')
    print('         VERSION 1.0')

def run_ss():
    if not shutil.which('ss'):
       print('ERROR: ss is not installed -- run: sudo apt install iproute2')
       return None
    if shutil.which('sudo'):
       command = ['sudo', 'ss', '-H', '-tunap']
    else:
          command = ['ss', '-H', '-tunap']

    try:
         a = subprocess.run(command, stdout=subprocess.PIPE, text=True, check=True, stderr=subprocess.DEVNULL)
  
    except subprocess.CalledProcessError as e:
             print(f'ERROR: ss failed (exit{e.returncode})')
             return None

    except FileNotFoundError:
             print("ERROR: ss not found")
             return None

    return a.stdout

def parse_ss(output):
    rows = []
    for line in output.splitlines():
        m = comp.match(line)
        if not m:
           continue
        d = m.groupdict()
        pm = proc.search(d['process'])
        d['proc_name'] = pm.group('name') if pm else None
        d['proc_id'] = pm.group('pid') if pm else None
        rows.append(d)
    return rows

def port_of(r):
    return int(r['local'].split(':')[-1])

def display(rows, show_all=False):
    if not show_all:
       rows = [r for r in rows if r['state'] == 'LISTEN']
    rows.sort(key=port_of)

    if not rows:
       print(" no connections found")
       return

    table = []
    for r in rows:
        table.append([
            str(port_of(r)),
            r['state'],
            r['proc_name'] or '-',
            r['proc_id'] or '-',
            r['local'],
         ])

    headers = ["PORT", "STATE", "PROCESS", "PID", "LOCAL"]
    min_widths = {"PROCESS": 16, "LOCAL": 22}

    widths = []
    for i, head in enumerate(headers):
        max_data = max((len(row[i]) for row in table), default=0)
        w = max(len(head), max_data, min_widths.get(head, 0))

        widths.append(w)

    right_align = {0}

    def fmt_row(cells):
        out = []
        for i, cell in enumerate(cells):
            align = ">" if i in right_align else "<"
            out.append(f'{cell:{align}{widths[i]}}')
        return "  ".join(out)

    header_line = fmt_row(headers)
    print(header_line)
    print("-" * len(header_line))
    for row in table:
        print(fmt_row(row))
    print(f'\n{len(table)} connection(s)')

if __name__ == "__main__":
     banner()
     show_all = "--all" in sys.argv or "-a" in sys.argv
 
     output = run_ss()
     if output is None:
        sys.exit(1)

     rows = parse_ss(output)

     display(rows, show_all)
    





















































































