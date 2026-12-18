# Evidence Offset Alignment Audit

- Total evidence passages aligned: **189**
- Whitespace-normalized exact matches: **68**
- RapidFuzz fallback matches: **121**
- Minimum similarity: **90.89%**
- Mean similarity: **99.12%**
- Flagged matches (< 95.0% similarity): **10**

## Flagged Matches

| Query ID | Doc ID | Ev # | Method | Similarity | Span |
| --- | --- | ---: | --- | ---: | --- |
| `financebench_id_02608` | `BESTBUY_2017_10K` | 0 | `rapidfuzz` | 92.50% | `[199772, 201306)` |
| `financebench_id_04417` | `BESTBUY_2019_10K` | 0 | `rapidfuzz` | 93.44% | `[193403, 194934)` |
| `financebench_id_04660` | `BLOCK_2016_10K` | 0 | `rapidfuzz` | 91.21% | `[237309, 239254)` |
| `financebench_id_07661` | `BLOCK_2020_10K` | 0 | `rapidfuzz` | 91.32% | `[339876, 343032)` |
| `financebench_id_10130` | `CORNING_2020_10K` | 0 | `rapidfuzz` | 93.38% | `[228622, 229751)` |
| `financebench_id_10130` | `CORNING_2020_10K` | 1 | `rapidfuzz` | 90.89% | `[230712, 232542)` |
| `financebench_id_02981` | `CORNING_2021_10K` | 0 | `rapidfuzz` | 92.15% | `[235649, 237267)` |
| `financebench_id_05915` | `CVSHEALTH_2018_10K` | 0 | `rapidfuzz` | 92.39% | `[1132898, 1134581)` |
| `financebench_id_05915` | `CVSHEALTH_2018_10K` | 1 | `rapidfuzz` | 92.03% | `[1135383, 1137179)` |
| `financebench_id_03849` | `MGMRESORTS_2020_10K` | 1 | `rapidfuzz` | 92.60% | `[294285, 297961)` |

### `financebench_id_02608` (`BESTBUY_2017_10K`, evidence #0, 92.50% via `rapidfuzz`)
- **Span**: `[199772, 201306)`
- **Evidence**: `Table of Contents Consolidated Statements of Earnings $ and shares in millions, except per share amounts Fiscal Years Ended January 28, 2017 January 30, 2016 January 31, 2015 Revenue $ 39,403 $ 39,528 $ 40,339 Costofgoodssold 29,963 30,3...`
- **Matched**: `Table of Contents Consolidated Statements of Earnings $ and shares in millions, except per share amounts Fiscal Years Ended January 28, 2017 January 30, 2016 January 31, 2015 Revenue $ 39,403 $ 39,528 $ 40,339 Cost of goods sold 29,963 3...`

### `financebench_id_04417` (`BESTBUY_2019_10K`, evidence #0, 93.44% via `rapidfuzz`)
- **Span**: `[193403, 194934)`
- **Evidence**: `Table of Contents Consolidated Balance Sheets $ in millions, except per share and share amounts February 2, 2019 February 3, 2018 Assets Current assets Cashandcashequivalents $ 1,980 $ 1,101 Short-terminvestments 2,032 Receivables,net 1,...`
- **Matched**: `d Balance Sheets $ in millions, except per share and share amounts February 2, 2019 February 3, 2018 Assets Current assets Cash and cash equivalents $ 1,980 $ 1,101 Short-term investments — 2,032 Receivables, net 1,015 1,049 Merchandise ...`

### `financebench_id_04660` (`BLOCK_2016_10K`, evidence #0, 91.21% via `rapidfuzz`)
- **Span**: `[237309, 239254)`
- **Evidence**: `SQUARE,INC. CONSOLIDATEDBALANCESHEETS (In thousands, except share and per share data) December31, 2016 2015 Assets Currentassets: Cashandcashequivalents $ 452,030 $ 461,329 Short-terminvestments 59,901 Restrictedcash 22,131 13,537 Settle...`
- **Matched**: `HEETS (In thousands, except share and per share data) December 31, 2016 2015 Assets Current assets: Cash and cash equivalents $ 452,030 $ 461,329 Short-term investments 59,901 — Restricted cash 22,131 13,537 Settlements receivable 321,10...`

### `financebench_id_07661` (`BLOCK_2020_10K`, evidence #0, 91.32% via `rapidfuzz`)
- **Span**: `[339876, 343032)`
- **Evidence**: `SQUARE, INC. CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) Year Ended December 31, 2020 2019 2018 Cash flows from operating activities: Netincome(loss) $ 213,105 $ 375,446 $ (38,453) Adjustmentstoreconcilenetlosstonetcashprovidedb...`
- **Matched**: `SQUARE, INC. CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) Year Ended December 31, 2020 2019 2018 Cash flows from operating activities: Net income (loss) $ 213,105 $ 375,446 $ (38,453) Adjustments to reconcile net loss to net cash...`

### `financebench_id_10130` (`CORNING_2020_10K`, evidence #0, 93.38% via `rapidfuzz`)
- **Span**: `[228622, 229751)`
- **Evidence**: `Index Consolidated Statements of Income Corning Incorporated and Subsidiary Companies YearendedDecember31, (Inmillions,exceptpershareamounts) 2020 2019 2018 Netsales $ 11,303 $ 11,503 $ 11,290 Costofsales 7,772 7,468 6,829 Grossmargin 3,...`
- **Matched**: `nsolidated Statements of Income Corning Incorporated and Subsidiary Companies Year ended December 31, (In millions, except per share amounts) 2020 2019 2018 Net sales $ 11,303 $ 11,503 $ 11,290 Cost of sales 7,772 7,468 6,829 Gross margi...`

### `financebench_id_10130` (`CORNING_2020_10K`, evidence #1, 90.89% via `rapidfuzz`)
- **Span**: `[230712, 232542)`
- **Evidence**: `Index Consolidated Balance Sheets Corning Incorporated and Subsidiary Companies December31, (Inmillions,exceptshareandpershareamounts) 2020 2019 Assets Currentassets: Cashandcashequivalents $ 2,672 $ 2,434 Tradeaccountsreceivable,netofdo...`
- **Matched**: `are and per share amounts) 2020 2019 Assets Current assets: Cash and cash equivalents $ 2,672 $ 2,434 Trade accounts receivable, net of doubtful accounts - $46 and $41 2,133 1,836 Inventories, net (Note 6) 2,438 2,320 Other current asset...`

### `financebench_id_02981` (`CORNING_2021_10K`, evidence #0, 92.15% via `rapidfuzz`)
- **Span**: `[235649, 237267)`
- **Evidence**: `TableofContents Consolidated Statements of Income Corning Incorporated and Subsidiary Companies YearendedDecember31, (Inmillions,exceptpershareamounts) 2021 2020 2019 Netsales $ 14,082 $ 11,303 $ 11,503 Costofsales 9,019 7,772 7,468 Gros...`
- **Matched**: `ents Consolidated Statements of Income Corning Incorporated and Subsidiary Companies Year ended December 31, (In millions, except per share amounts) 2021 2020 2019 Net sales $ 14,082 $ 11,303 $ 11,503 Cost of sales 9,019 7,772 7,468 Gros...`

### `financebench_id_05915` (`CVSHEALTH_2018_10K`, evidence #0, 92.39% via `rapidfuzz`)
- **Span**: `[1132898, 1134581)`
- **Evidence**: `ConsolidatedStatementsofOperations FortheYearsEndedDecember31, In millions, except per share amounts 2018 2017 2016 Revenues: Products $ 183,910 $ 180,063 $ 173,377 Premiums 8,184 3,558 3,069 Services 1,825 1,144 1,080 Netinvestmentincom...`
- **Matched**: `n millions, except per share amounts 2018 2017 2016 Revenues: Products $ 183,910 $ 180,063 $ 173,377 Premiums 8,184 3,558 3,069 Services 1,825 1,144 1,080 Net investment income 660 21 20 Total revenues 194,579 184,786 177,546 Operating c...`

### `financebench_id_05915` (`CVSHEALTH_2018_10K`, evidence #1, 92.03% via `rapidfuzz`)
- **Span**: `[1135383, 1137179)`
- **Evidence**: `ConsolidatedBalanceSheets AtDecember31, In millions, except per share amounts 2018 2017 Assets: Cashandcashequivalents $ 4,059 $ 1,696 Investments 2,522 111 Accountsreceivable,net 17,631 13,181 Inventories 16,450 15,296 Othercurrentasset...`
- **Matched**: `ember 31, In millions, except per share amounts 2018 2017 Assets: Cash and cash equivalents $ 4,059 $ 1,696 Investments 2,522 111 Accounts receivable, net 17,631 13,181 Inventories 16,450 15,296 Other current assets 4,581 945 Total curre...`

### `financebench_id_03849` (`MGMRESORTS_2020_10K`, evidence #1, 92.60% via `rapidfuzz`)
- **Span**: `[294285, 297961)`
- **Evidence**: `MGM RESORTS INTERNATIONAL AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) Year Ended December 31, 2020 2019 2018 Cash flows from operating activities Netincome(loss) $ (1,319,907) $ 2,214,380 $ 583,894 Adjustmentsto...`
- **Matched**: `M RESORTS INTERNATIONAL AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) Year Ended December 31, 2020 2019 2018 Cash flows from operating activities Net income (loss) $ (1,319,907) $ 2,214,380 $ 583,894 Adjustments t...`
