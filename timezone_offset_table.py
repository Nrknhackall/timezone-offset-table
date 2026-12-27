"""Generate a daily UTC-offset table using the local IANA timezone database."""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date, datetime, time, timedelta
from io import StringIO
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def build_table(zone_name: str, start: date, end: date) -> list[tuple[str, str, str, str]]:
    if end < start:
        raise ValueError("end date must not be earlier than start date")
    zone = ZoneInfo(zone_name)
    rows = []
    current = start
    while True:
        local_noon = datetime.combine(current, time(12), tzinfo=zone)
        offset = local_noon.utcoffset()
        if offset is None:
            raise ValueError(f"timezone {zone_name!r} did not provide a UTC offset")
        seconds = int(offset.total_seconds())
        sign = "+" if seconds >= 0 else "-"
        hours, remaining_seconds = divmod(abs(seconds), 3600)
        minutes, offset_seconds = divmod(remaining_seconds, 60)
        offset_text = f"{sign}{hours:02d}:{minutes:02d}"
        if offset_seconds:
            offset_text += f":{offset_seconds:02d}"
        dst = "yes" if local_noon.dst() and local_noon.dst() != timedelta(0) else "no"
        rows.append((current.isoformat(), offset_text, local_noon.tzname() or "", dst))
        if current == end:
            break
        current += timedelta(days=1)
    return rows


def render_csv(rows: list[tuple[str, str, str, str]]) -> str:
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("date", "utc_offset", "abbreviation", "dst"))
    writer.writerows(rows)
    return output.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print daily UTC offsets for an IANA timezone")
    parser.add_argument("timezone", help="IANA name such as Asia/Tokyo or America/New_York")
    parser.add_argument("start", type=date.fromisoformat, help="inclusive YYYY-MM-DD")
    parser.add_argument("end", type=date.fromisoformat, help="inclusive YYYY-MM-DD")
    args = parser.parse_args(argv)
    try:
        rows = build_table(args.timezone, args.start, args.end)
    except (ValueError, ZoneInfoNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render_csv(rows), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
