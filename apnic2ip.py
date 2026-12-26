#!/usr/bin/env python3
"""把 APNIC delegated-apnic-latest（apnic.txt）解析成 CN IPv4 CIDR 列表（ip.txt）。

输出格式与 sockgo 的 apnic_load_cidr_text() 对齐：每行一个 a.b.c.d/len，
无注释、无空行（程序自己会排序合并）。

用法：python3 tools/apnic2ip.py [apnic.txt] [ip.txt]
"""
import ipaddress
import sys


def main(argv):
    src = argv[1] if len(argv) > 1 else "apnic.txt"
    dst = argv[2] if len(argv) > 2 else "ip.txt"

    count = 0
    with open(src, "r", encoding="utf-8", errors="ignore") as fin, \
         open(dst, "w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line or line.startswith("#") or "|" not in line:
                continue
            parts = line.split("|")
            if len(parts) < 5:
                continue
            registry, cc, typ, start, value = parts[:5]
            if registry != "apnic" or cc != "CN" or typ != "ipv4":
                continue
            try:
                first = ipaddress.IPv4Address(start)
                amount = int(value)
            except ValueError:
                continue
            if amount <= 0:
                continue
            last = int(first) + amount - 1
            if last > 0xFFFFFFFF:
                last = 0xFFFFFFFF
            for net in ipaddress.summarize_address_range(
                    first, ipaddress.IPv4Address(last)):
                fout.write(f"{net}\n")
                count += 1

    print(f"{count} CIDRs -> {dst}")


if __name__ == "__main__":
    main(sys.argv)
