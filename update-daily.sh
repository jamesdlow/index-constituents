#!/bin/sh
# Fetch every index, then archive today's files under docs/YYYY/MM/DD and,
# on the first run of each month, under docs/YYYY/MM (the original monthly
# archive layout from yfiua/index-constituents).
# Run in UTC to align with the GitHub Actions schedule.
if [ -n "$DATE_OVERRIDE" ]; then
  year=$(date -u -d "$DATE_OVERRIDE" +%Y)
  month=$(date -u -d "$DATE_OVERRIDE" +%m)
  day=$(date -u -d "$DATE_OVERRIDE" +%d)
else
  year=$(date -u +%Y)
  month=$(date -u +%m)
  day=$(date -u +%d)
fi
echo "Date: $year-$month-$day"

mkdir -p "docs/$year/$month/$day"

# retrieve data
./get-constituents.py
fetch_status=$?

# daily archive
cp docs/constituents-*.csv docs/constituents-*.json "docs/$year/$month/$day/"

# monthly archive: keep the first snapshot of the month
for f in docs/constituents-*.csv docs/constituents-*.json; do
  [ -e "docs/$year/$month/$(basename "$f")" ] || cp "$f" "docs/$year/$month/"
done

# update timestamp in index.html
./update-timestamp.sh

# propagate fetch failure so CI can detect it
exit $fetch_status
