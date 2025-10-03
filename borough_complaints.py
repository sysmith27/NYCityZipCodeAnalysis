import sys
import argparse
import csv
from datetime import datetime
from collections import Counter
from typing import Optional

DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S",    # e.g. 2024-01-05 13:45:00
    "%m/%d/%Y %I:%M:%S %p", # e.g. 01/05/2024 01:45:00 PM
    "%Y-%m-%dT%H:%M:%S",    # ISO-ish
    "%Y-%m-%d",             # date only
    "%m/%d/%Y"              # US style date only
]

def parse_date(s: str) -> Optional[datetime]:
    if not s:
        return None
    s = s.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt)
        except Exception:
            continue
    # try to parse common timezone suffixes (strip Z, etc.)
    if s.endswith("Z"):
        try:
            return datetime.strptime(s.rstrip("Z"), "%Y-%m-%dT%H:%M:%S")
        except Exception:
            pass
    # fallback: try parsing only date prefix
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", help="The csv file to analyze")
    parser.add_argument("start", help="Start date (inclusive) YYYY-MM-DD")
    parser.add_argument("end", help="End date (inclusive) YYYY-MM-DD")
    parser.add_argument("output", help="Output file")
    args = parser.parse_args()

    start_dt = datetime.fromisoformat(args.start)
    end_dt = datetime.fromisoformat(args.end)
    counts = Counter()
    
    df = open(args.csv_file, "r")
    count = 0
    line_iterator = iter(df)
    line_iterator.__next__() #skip header line
    for line in line_iterator:
        parts = line.strip().split(',')
        if len(parts) > 1:
            dt = parse_date(parts[1])
            if not (start_dt.date() <= dt.date() <= end_dt.date()):
                continue
            borough = parts[25]
            complaint = parts[5]
            counts[(complaint, borough)] += 1
            print(dt)
            print(borough)
            print(complaint)
            count = count + 1

    rows_out = []
    for (complaint, borough), cnt in sorted(counts.items(), key=lambda x: (-x[1], x[0])):
        rows_out.append((complaint, borough, cnt))

    out_fh = open(args.output, "w", newline='', encoding='utf-8') if args.output else sys.stdout
    writer = csv.writer(out_fh)
    writer.writerow(["complaint type", "borough", "count"])
    for complaint, borough, cnt in rows_out:
        writer.writerow([complaint, borough, str(cnt)])
    if args.output:
        out_fh.close()




if __name__ == "__main__":
    main()