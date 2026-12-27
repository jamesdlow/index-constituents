# Change log

## 2026-12-27

### Fixed

- **CSI 500 was the wrong index.** Since April 2025 the script had downloaded CSI code `000500` ("Mainland Enterprises", 600 members) instead of `000905` (CSI 500). `constituents-csi500` is correct from 27 December 2026.
- CSI 300, CSI 500 and CSI 1000 lists that are larger than the index should be are now rejected, so a wrong code fails the run instead of being published.

### Removed

- The 11 CSI 500 snapshots dated 2025-04-01 to 2026-12-15, which held that other index. They remain in git history. CSI 500 now has no snapshots between February 2024 and 27 December 2026, so its `last_changed` of 2026-12-27 marks this correction, not a change in the index.
