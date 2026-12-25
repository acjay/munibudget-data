#!/bin/bash
# runs scripts 60+61 on every adopted-budget PDF listed below, in parallel; logs to data/interim/munibudget/logs
cd "$(dirname "$0")/.."
L=data/interim/munibudget/logs; mkdir -p $L
while IFS='|' read n p y; do
  [ -z "$n" ] && continue
  (timeout 170 scripts/run_mb.sh "$n" "$p" "$y" > $L/$n.txt 2>&1 &)
done <<'SPECS'
metuchen_2024|town_metuchen/2024/400-2024-adopted-budget__pdf_2024_Adopted_Budget__pdf_1.01_MB.pdf|2024
metuchen_2025|town_metuchen/2025/1308-2025-adopted-budget__pdf_2025_Adopted_Budget__pdf_1.16_MB.pdf|2025
metuchen_2026|town_metuchen/2026/1786-2026-adopted-budget__pdf_2026_Adopted_Budget__pdf_1.20_MB.pdf|2026
edison_2024|town_edison/1205_certifiedadoptbudget_2024.pdf|2024
edison_2025|town_edison/1205_certifiedadoptbudget_2025.pdf|2025
edison_2026|town_edison/1205_certifiedadoptbudget_2026.pdf|2026
southplainfield_2024|town_south_plainfield/2024/2024_Signed_Adopted_Budget.pdf|2024
southplainfield_2025|town_south_plainfield/2025/2025_Municipal_Budget_Adoption.unsigned.pdf|2025
southplainfield_2026|town_south_plainfield/2026/2026_Municipal_Budget.pdf|2026
piscataway_2026|town_piscataway/2026_municipal_budget_certified.pdf|2026
SPECS
