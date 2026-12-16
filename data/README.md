# Offline Dataset Folder

This directory stores optional offline sample inputs or generated village family lists for **Project 3 (100 families)**.

## Planned Schema (Example)

If the team loads initial families from a CSV/text file instead of generating them solely in memory, keep the format simple and offline:

| Column | Example | Description |
|--------|---------|-------------|
| `family_id` | `FAM-001` | Unique family ID (`1..100`) |
| `head_name` | `Amina Moussa` | Household representative name |
| `quarter` | `North Quarter` | Optional village zone (customization <= 20%) |

> Note: Do not use external CSV/pandas libraries if parsing files manually—stick to standard built-in file I/O (`open()`) and manual parsing without `list.append()`.
