# Automated checks (scripts/30_checks.py)

## 1. Taxable class values sum to net taxable value (tolerance 1%)
|                            |   rows |   beyond_1pct |   median_pct_diff |
|:---------------------------|-------:|--------------:|------------------:|
| ('DLGS lirateables', 2016) |    564 |             8 |            -0.075 |
| ('DLGS lirateables', 2017) |    564 |             4 |            -0.065 |
| ('DLGS lirateables', 2018) |    564 |             5 |            -0.054 |
| ('DLGS lirateables', 2019) |    564 |             4 |            -0.038 |
| ('DLGS lirateables', 2020) |    564 |             5 |            -0.026 |
| ('DLGS lirateables', 2021) |    564 |             5 |            -0.031 |
| ('DLGS lirateables', 2022) |    564 |             3 |            -0.026 |
| ('MOD-IV', 2021)           |    564 |             5 |            -0.031 |
| ('MOD-IV', 2022)           |    564 |             3 |            -0.026 |
| ('MOD-IV', 2023)           |    564 |             3 |            -0     |
| ('MOD-IV', 2024)           |    564 |             2 |            -0     |
| ('MOD-IV', 2025)           |    564 |             2 |             0     |
| ('MOD-IV', 2026)           |    489 |             1 |             0     |

Tier 1 towns beyond 1%: none

## 2. Published general rate x net taxable ~ published total levy (tolerance 1%)
|   year |   rows |   beyond_1pct |   median_pct_diff |
|-------:|-------:|--------------:|------------------:|
|   2016 |    564 |             2 |             0.018 |
|   2017 |    564 |             0 |             0.017 |
|   2018 |    564 |             0 |             0.017 |
|   2019 |    564 |             0 |             0.019 |
|   2020 |    564 |             0 |             0.018 |
|   2021 |    564 |            61 |             0.015 |
|   2022 |    564 |            24 |             0.017 |
|   2023 |    564 |             0 |             0.017 |
|   2024 |    564 |             0 |             0.016 |
|   2025 |    564 |             0 |             0.017 |
|   2026 |    489 |             0 |             0.017 |

Tier 1 beyond 1%: none

## 3. Levy components sum to total levy (0.2%)
6129 town-years checked, 2 beyond tolerance: 0247/2016 -0.24%, 0510/2016 0.93%
Component rates sum to published general rate within 0.005: 98.5% of 6129; beyond 0.02: 87 (published rates are rounded to 3 decimals and component rates are computed, so small gaps are expected)

## 4. UFB anticipated revenues total = appropriations by service total (tolerance $1)
|   year |   town_years |   unequal |
|-------:|-------------:|----------:|
|   2016 |          529 |       145 |
|   2017 |          539 |       135 |
|   2018 |          544 |       141 |
|   2019 |          548 |       149 |
|   2020 |          537 |       140 |
|   2021 |          519 |       138 |
|   2022 |          551 |       140 |
|   2023 |          559 |       160 |
|   2024 |          547 |       151 |
|   2025 |          549 |       169 |
|   2026 |          525 |       154 |

Tier 1 town-years unequal: 1205/2019: 88,741.78, 1205/2022: 4,396,768.93, 1205/2023: 5,735,120.37, 1205/2024: -43,468,805.64, 1205/2025: 2,256,604.26, 1205/2026: 2,194,920.84, 1210/2016: -64,144.65, 1210/2018: 32,937.28, 1210/2022: -784,888.46, 1217/2018: 1.00, 1217/2020: -1,463,985.00, 1217/2021: 97,787,946.87, 1217/2022: -50,000.00, 1217/2025: -970,000.00, 1222/2019: -10,754.07, 1222/2025: 293,533.49

## 5. Spending outside the general budget vs the revenue that pays for it
Spending outside the general budget = by-service appropriations minus general-budget appropriations (scripts/35): grants, open space, trust funds and utilities together. The revenue is the other funds' anticipated revenue plus the grants, which the form counts inside general-budget revenue.
5284 town-years. All together: $25.32 billion of spending, $22.50 billion of other funds' revenue and $3.41 billion of grants. Within 5% in 3567 town-years (68%).
Towns do not all fill in the form the same way: in the 2024 budget of Piscataway (1217), for example, the grants column is empty and the grants are in the general budget. So this spending cannot be split into grants and other funds, and must not be shown as grants.

## 6. Join orphans
- ratables: 0 muni_codes not in municipalities.csv []
- tax_levies: 0 muni_codes not in municipalities.csv []
- muni_revenues: 0 muni_codes not in municipalities.csv []
- muni_appropriations: 0 muni_codes not in municipalities.csv []
- demographics: 0 muni_codes not in municipalities.csv []
- avg_residential_bill: 0 muni_codes not in municipalities.csv []
- school_districts.member_munis: 0 not in municipalities []
- school_finance districts not in school_districts: 0; school_outcomes_2024: 0
- Tier 1 districts present: 233120=True, 231290=True, 235850=True, 232150=True, 234910=True, 234130=True

## 7. Tier 1 adopted-budget PDFs vs tidy tables (data/interim/check_tier1_budget_pdf_vs_tidy.csv)
|   muni_code |   year | rev_eq_app_in_pdf   |    pdf_rev_vs_ufb |   local_tax_vs_taxation_municipal |   raised_vs_taxation_municipal_plus_library |   grant_rev_minus_grant_app |
|------------:|-------:|:--------------------|------------------:|----------------------------------:|--------------------------------------------:|----------------------------:|
|        0251 |   2015 | True                |     nan           |                     nan           |                                 3.33913e+07 |             -2920           |
|        0251 |   2017 | True                |   20000           |                       0           |                                 0           |             -2919           |
|        0251 |   2018 | False               |      -5.0082e+07  |                       0           |                                 0           |             -2919           |
|        0708 |   2012 | True                |     nan           |                     nan           |                                 9.47431e+06 |             -9738           |
|        0708 |   2013 | True                |     nan           |                     nan           |                                 1.03623e+07 |             -9738           |
|        0708 |   2015 | True                |     nan           |                     nan           |                                 1.0911e+07  |                 0           |
|        0708 |   2016 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2020 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2022 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2023 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2024 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        0708 |   2026 | True                |       0           |                     nan           |                                 1.46669e+07 |                 0           |
|        0710 |   2008 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2009 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2010 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2011 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2012 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2013 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2014 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2015 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        0710 |   2016 | False               |     nan           |                       0           |                               nan           |               nan           |
|        0710 |   2017 | False               |     nan           |                       0           |                               nan           |               nan           |
|        0710 |   2018 | False               |     nan           |                       0           |                               nan           |               nan           |
|        0710 |   2019 | False               |     nan           |                       0           |                               nan           |               nan           |
|        0710 |   2020 | True                |       0           |                       0           |                                 0           |            -35000           |
|        0710 |   2021 | True                |      -0           |                       0           |                                -0           |            -15523           |
|        0710 |   2022 | True                |       0           |                       0           |                                 0           |            -39914.9         |
|        0710 |   2023 | True                |       0           |                       0           |                               nan           |             -7639.63        |
|        0710 |   2024 | True                |       0           |                       0           |                                 0           |            -12336           |
|        0710 |   2025 | True                |      -0           |                       0           |                                 0           |             -9465.25        |
|        0710 |   2026 | True                |       0           |                     nan           |                                 4.55429e+07 |             -7625           |
|        0719 |   2012 | False               |     nan           |                     nan           |                                 2.13505e+07 |               nan           |
|        0719 |   2016 | True                |      -0           |                       0           |                                 0           |            235312           |
|        0719 |   2021 | True                |       0           |                       0           |                                 0           |                 0           |
|        0719 |   2022 | True                |       0           |                       0           |                                 0           |                 0           |
|        0719 |   2023 | True                |       0           |                       0           |                                 0           |                 0           |
|        0719 |   2024 | True                |       0           |                       0           |                                 0           |                 0           |
|        0719 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        0719 |   2026 | True                |       0           |                     nan           |                                 3.18699e+07 |                 0           |
|        1113 |   2019 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1114 |   2021 | True                |       0           |                       0           |                                 0           |            -10000           |
|        1114 |   2022 | True                |       0           |                       0           |                                 0           |            -10000           |
|        1114 |   2023 | True                |       0           |                       0           |                                 0           |            -10000           |
|        1114 |   2024 | True                |      -0           |                       0           |                                 0           |            -10000           |
|        1114 |   2025 | True                |      -0           |                       0           |                                 0           |                 0           |
|        1114 |   2026 | True                |       0           |                       0           |                                 0           |                 0           |
|        1202 |   2022 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1202 |   2023 | True                |       0           |                       0           |                                 0           |                 0           |
|        1202 |   2024 | True                |       0           |                       0           |                                 0           |                 0           |
|        1202 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        1203 |   2016 | False               |     nan           |                     nan           |                               nan           |                 0           |
|        1203 |   2017 | False               |       0           |                     nan           |                               nan           |             -2100           |
|        1203 |   2018 | False               |     nan           |                     nan           |                               nan           |             -2100           |
|        1203 |   2019 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1203 |   2020 | True                |       0           |                       0           |                                 0           |             -4100           |
|        1203 |   2023 | True                |       0           |                       0           |                                 0           |             -1840           |
|        1203 |   2025 | True                |       0           |                       0           |                                 0           |             -2238.5         |
|        1203 |   2026 | True                |       0           |                       0           |                                 0           |            106141           |
|        1204 |   2012 | True                |     nan           |                     nan           |                                 3.50235e+07 |            965465           |
|        1204 |   2018 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1204 |   2020 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1204 |   2021 | True                |   86266           |                       0           |                                 0           |                 0           |
|        1204 |   2022 | True                | -382808           |                       0           |                                 0           |                 0           |
|        1204 |   2023 | True                |       0           |                      -0.01        |                                -0.01        |            -50000           |
|        1204 |   2024 | True                |     nan           |                       0           |                                 0           |           -305000           |
|        1204 |   2025 | True                | -386861           |                       0           |                                 0           |            -25200           |
|        1204 |   2026 | True                |       0           |                       0           |                                 0           |            -10200           |
|        1205 |   2021 | True                |       0           |                       0           |                                 0           |                 0           |
|        1205 |   2023 | True                |       0           |                       0           |                                 0           |            -31126.5         |
|        1205 |   2024 | True                |       0           |                       0           |                                 0           |             -9353.75        |
|        1205 |   2025 | True                |       0           |                       0           |                                 0           |            -10478.8         |
|        1205 |   2026 | True                |    2000           |                       0           |                                 0           |            -89569           |
|        1206 |   2025 | True                |      -1.14102e+07 |                       0           |                                 0           |                 0           |
|        1207 |   2022 | True                |       0           |                       0           |                                 0           |            458084           |
|        1207 |   2023 | True                |       0           |                       0           |                                 0           |            -26916           |
|        1207 |   2024 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1207 |   2025 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1207 |   2026 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1208 |   2016 | False               |       0           |                     nan           |                                 0           |             -1876           |
|        1208 |   2017 | False               |       0           |                     nan           |                                 0           |               nan           |
|        1208 |   2018 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1208 |   2019 | False               |     nan           |                     nan           |                               nan           |             -1876           |
|        1208 |   2020 | True                |       0           |                       0           |                                 0           |             -1876           |
|        1208 |   2021 | True                |       0           |                       0           |                                 0           |             -1876           |
|        1208 |   2022 | True                |  -56752.5         |                       0           |                                 0           |                 0           |
|        1208 |   2023 | True                |  214000           |                       0           |                                 0           |                 0           |
|        1208 |   2024 | True                |  639333           |                       0           |                                 0           |              3800           |
|        1208 |   2025 | True                |     nan           |                       0           |                                 0           |                 0           |
|        1208 |   2026 | True                |  -58921.2         |                       0           |                                 0           |                 0           |
|        1210 |   2020 | True                |       0           |                       0           |                                 0           |                 0           |
|        1210 |   2021 | True                |     nan           |                       0           |                                 0           |             -6424           |
|        1210 |   2022 | True                |       0           |                       0           |                                 0           |             17851.4         |
|        1210 |   2023 | True                |       0           |                       0           |                                 0           |            -15066.3         |
|        1210 |   2024 | True                |       0           |                       0           |                                 0           |            -38800           |
|        1210 |   2025 | True                |      -0           |                       0           |                                -0           |                 0           |
|        1210 |   2026 | True                |     nan           |                       0           |                                 0           |            -25000           |
|        1212 |   2024 | False               |     nan           |                       0           |                               nan           |               nan           |
|        1212 |   2025 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1212 |   2026 | True                |       0           |                       0           |                                 0           |            -10000           |
|        1214 |   2015 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1214 |   2016 | False               |     nan           |                      -3.094e+07   |                               nan           |               nan           |
|        1214 |   2019 | True                |       0           |                       0           |                                 1.49328e+06 |            -36560.5         |
|        1214 |   2021 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1214 |   2022 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1214 |   2024 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1215 |   2015 | True                |     nan           |                     nan           |                               nan           |               nan           |
|        1215 |   2016 | True                |     nan           |                 -510913           |                               nan           |               nan           |
|        1215 |   2017 | False               |     nan           |                 -286002           |                           -276219           |               nan           |
|        1215 |   2018 | True                | -738790           |                 -897578           |                           -914309           |            -40370.5         |
|        1215 |   2019 | True                |     nan           |                 -237584           |                           -261094           |               nan           |
|        1215 |   2020 | False               |     nan           |                 -431378           |                           -478245           |               nan           |
|        1215 |   2021 | False               |     nan           |                  118624           |                            -37748.4         |               nan           |
|        1215 |   2022 | True                |       0           |                      -1.07647e+06 |                                -1.22572e+06 |            -20000           |
|        1215 |   2023 | True                |  367257           |                      -3.53746e+06 |                                -3.73829e+06 |            -15000           |
|        1215 |   2025 | True                |       0           |                 -881293           |                                -1.14092e+06 |            -15000           |
|        1215 |   2026 | True                |       0           |                 -924865           |                                -1.12807e+06 |            -10000           |
|        1215 |   2027 | True                |     nan           |                     nan           |                                 4.84296e+07 |            -10000           |
|        1216 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        1217 |   2017 | True                |      -0           |                       0           |                                 0           |            -50000           |
|        1217 |   2018 | True                |      -0           |                       0           |                                 0           |            788011           |
|        1217 |   2020 | True                |       0           |                       0           |                                 0           |           -100000           |
|        1217 |   2021 | True                |       0           |                       0           |                                 0           |           -125000           |
|        1217 |   2022 | True                |       0           |                       0           |                                 0           |           -150000           |
|        1217 |   2026 | True                |       0.23        |                       0           |                                -0           |           -100000           |
|        1218 |   2016 | False               |       0           |                       0           |                                 0           |           -286055           |
|        1218 |   2017 | False               |       0           |                       0           |                                 0           |               nan           |
|        1218 |   2018 | False               |       0           |                       0           |                                 0           |               nan           |
|        1218 |   2019 | False               |       0           |                       0           |                               nan           |               nan           |
|        1218 |   2020 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1218 |   2021 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1218 |   2022 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1218 |   2023 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1219 |   2016 | False               |       0           |                       0           |                               nan           |               nan           |
|        1219 |   2017 | False               |       0           |                       0           |                               nan           |               nan           |
|        1219 |   2018 | False               |       0           |                       0           |                               nan           |               nan           |
|        1219 |   2019 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1219 |   2020 | True                |       0           |                       0           |                                 0           |            -12663.8         |
|        1219 |   2021 | True                |       4.535e+06   |                       0           |                                 0           |             -2000           |
|        1219 |   2022 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1219 |   2023 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1219 |   2025 | True                |       0           |                       0           |                                 0           |            -54545.7         |
|        1219 |   2026 | False               | -474471           |                     nan           |                               nan           |               nan           |
|        1221 |   2014 | True                |     nan           |                     nan           |                                 3.04304e+07 |                 0           |
|        1221 |   2016 | True                |       0           |                       0           |                                 0           |                 0           |
|        1221 |   2017 | True                |       0           |                       0           |                                 0           |            310000           |
|        1221 |   2018 | False               |     nan           |                     nan           |                               nan           |               nan           |
|        1221 |   2019 | False               |       0           |                     nan           |                               nan           |               nan           |
|        1221 |   2021 | True                |       0           |                       0           |                                 0           |            902949           |
|        1221 |   2022 | True                |       0           |                       0           |                                 0           |                 0           |
|        1221 |   2023 | True                |       0           |                       0           |                                 0           |                 1.98025e+06 |
|        1221 |   2024 | False               |     nan           |                       0           |                               nan           |               nan           |
|        1221 |   2025 | True                |     nan           |                       1.19899e+06 |                                 1.19899e+06 |                 0           |
|        1221 |   2026 | True                |     nan           |                       0           |                                 0           |                 0           |
|        1222 |   2023 | True                |       0           |                       0           |                                 0           |             -4000           |
|        1222 |   2024 | True                |       0           |                       0           |                                 0           |             -4000           |
|        1222 |   2025 | True                |       0           |                       0           |                                 0           |             -4000           |
|        1222 |   2026 | True                |       0           |                       0           |                                 0           |             -4000           |
|        1225 |   2021 | True                |       0           |                      -3.02846e+06 |                                -3.30728e+06 |             -5000           |
|        1404 |   2020 | True                |       1.00833e+07 |                       0           |                                 0           |             -3750           |
|        1404 |   2022 | True                |       0           |                       0           |                                 0           |            196250           |
|        1404 |   2023 | True                |       0           |                       0           |                                 0           |             -3750           |
|        1404 |   2024 | True                |    5600           |                       0           |                                 0           |             -3750           |
|        1404 |   2025 | True                |       0           |                       0           |                                 0           |             -3750           |
|        1404 |   2026 | True                |       0           |                       0           |                                 0           |             -3750           |
|        1405 |   2023 | True                |       0           |                       0           |                                 0           |            -34000           |
|        1405 |   2024 | True                |       0           |                       0           |                                 0           |            -34000           |
|        1405 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        1405 |   2026 | False               |       0           |                       0           |                               nan           |               nan           |
|        1417 |   2016 | True                |      -0           |                       0           |                                 0           |             -3104.75        |
|        1417 |   2018 | True                |       0           |                       0           |                                 0           |             -3104.25        |
|        1417 |   2019 | True                |       0           |                       0           |                                 0           |             -3104.25        |
|        1417 |   2020 | True                |       0           |                       0           |                                 0           |             -3104.25        |
|        1417 |   2021 | True                |       0           |                       0           |                                 0           |             -3104.25        |
|        1417 |   2022 | True                |       0           |                       0           |                                 0           |                 0           |
|        1417 |   2023 | True                |       0           |                       0           |                                 0           |                 0           |
|        1417 |   2024 | True                |       0           |                       0           |                                 0           |                 0           |
|        1417 |   2025 | True                |       0           |                       0           |                                 0           |                 0           |
|        1417 |   2026 | True                |       0           |                       0           |                                 0           |                 0           |
|        1806 |   2021 | True                |     nan           |                       0           |                                 0           |           -327674           |
|        1806 |   2022 | True                |       0           |                       0           |                                 0           |                 0           |
|        1806 |   2023 | True                |       0           |                       0           |                                 0           |            -14680.9         |
|        1806 |   2024 | True                |       0           |                       0           |                                 0           |             -3750           |
|        1806 |   2025 | True                |       0           |                       0           |                                 0           |             -2821.92        |
|        2003 |   2024 | True                |       0           |                       0           |                                 0           |             -3237           |
|        2003 |   2025 | True                |       0           |                       0           |                                 0           |             -3236.5         |
|        2003 |   2026 | True                |       0           |                       0           |                                 0           |             -2567           |
|        2011 |   2007 | False               |     nan           |                     nan           |                                 9.22374e+06 |               nan           |
|        2011 |   2010 | False               |     nan           |                     nan           |                                 1.11521e+08 |               nan           |
|        2011 |   2017 | False               |      -6.97903e+06 |                       0           |                               nan           |               nan           |
|        2011 |   2020 | True                |       0           |                       0           |                                 0           |            317783           |
|        2011 |   2021 | True                |       0           |                       0           |                                 0           |            380783           |
|        2011 |   2022 | True                |       0           |                       0           |                                 0           |            357872           |
|        2011 |   2023 | True                |       1.6674e+07  |                       0           |                                 0           |            250278           |
|        2011 |   2024 | True                |       0           |                       0           |                                 0           |            378582           |
|        2011 |   2025 | True                |       0           |                       0           |                                 0           |            278351           |
|        2011 |   2026 | True                |       0           |                       0           |                                 0           |            -22400           |
|        2018 |   2008 | True                |     nan           |                     nan           |                                 2.95691e+07 |                 0           |
|        2018 |   2010 | True                |     nan           |                     nan           |                                 3.08281e+07 |             -2850           |
|        2018 |   2011 | True                |     nan           |                     nan           |                               nan           |                 0           |
|        2018 |   2020 | True                |      -0           |                       0           |                                 2.47974e+06 |                 0           |
|        2018 |   2022 | True                |       0           |                       0           |                                 3.46265e+06 |                 0           |
|        2018 |   2023 | False               |       7.04495e+07 |                       0           |                                 3.46073e+06 |                 0           |
|        2018 |   2024 | True                |       0           |                       0           |                                 3.84133e+06 |                 0           |
|        2020 |   2020 | True                |       0           |                       0           |                                 0           |             -6663           |
|        2020 |   2024 | True                |       0           |                       0           |                                 0           |                 0           |
