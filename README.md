# Timezone Offset Table

Print a CSV table of each date's UTC offset, timezone abbreviation, and daylight-saving indicator for an IANA timezone. The local timezone database is used; no network request is made. Each date is sampled at local noon. Historical offsets with nonzero seconds include a `:SS` suffix; modern minute-aligned offsets keep the `±HH:MM` form.

```powershell
python timezone_offset_table.py America/New_York 2024-03-08 2024-03-12
```

Requires Python 3.10+ and an available IANA timezone database (`zoneinfo`). Exit status is 0 on success and 2 for an unknown zone or invalid date range.

Run tests with `python -m unittest discover -s tests -v`.
