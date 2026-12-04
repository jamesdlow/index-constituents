#!/bin/sh
# Fetch every index, then archive the lists that changed under
# docs/YYYY/MM/DD (see update-archive.py).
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

# retrieve data
./get-constituents.py
fetch_status=$?

# archive the lists that changed under docs/YYYY/MM/DD and update
# docs/snapshots.json and docs/updated.json
./update-archive.py || fetch_status=1

# refresh the Updated column of the README's Supported indices table
./gen-supported-indices-md.py --write || fetch_status=1

# update timestamp in index.html
./update-timestamp.sh

# propagate fetch failure so CI can detect it
exit $fetch_status
