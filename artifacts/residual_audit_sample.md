# Residual Grounded Failure Audit Sample

- Recall threshold: **0.5**
- Total `RESIDUAL_GROUNDED_FAILURE` traces observed: **36**
- Exported sample count: **25**

## 1. `fixed_dense_no_rerank` :: `financebench_id_01279`

- **Question**: Among operations, investing, and financing activities, which brought in the most (or lost the least) cash flow for AMD in FY22?
- **Gold Answer**: In 2022, AMD brought in the most cashflow from Operations
- **Model Answer**: ABSTAIN: Insufficient information in the provided context.

### Gold Evidence Spans

[1] `AMD_2022_10K` [234233, 236401):

```
d Micro Devices, Inc.
Consolidated Statements of Cash Flows
Year Ended
December 31,
2022
December 25,
2021
December 26,
2020
(In millions)
Cash flows from operating activities:
Net income
$
1,320
$
3,162
$
2,490
Adjustments to reconcile net income to net cash provided by operating activities:
Depreciation and amortization
4,174
407
312
Stock-based compensation
1,081
379
274
Amortization of debt discount and issuance costs
—
5
14
Amortization of operating lease right-of-use assets
88
56
42
Amortization of inventory fair value adjustment
189
—
—
Loss on debt redemption, repurchase and conversion
—
7
54
Loss on sale or disposal of property and equipment
16
34
33
Deferred income taxes
(1,505)
308
(1,223)
(Gains) losses on equity investments, net
62
(56)
(2)
Other
(14)
(7)
8
Changes in opera...
```

### Packed Context Snippets

[1] `AMD_2015_10K` [15124, 17388):

```
affect AMD’s
business.

For a discussion of the factors that could cause actual results to differ materially from the forward-looking statements, see “Part I, Item 1A-Risk Factors” and the “Financial
Condition” section set forth in “Part II, Item 7-Management’s Discussion and Analysis of Financial Condition and Results of Operations,” or MD&A, beginning on page 35
below and such other risks and uncertainties as set forth below in this report or detailed in our other Securities and Exchange Commission (SEC) reports and filings. We
assume no obligation to update forward-looking statements.

General
We are a global semiconductor company primarily offering:
•
x86 microprocessors, as a standalone central processing unit (CPU) or as incorporated into an accelerated processing unit (APU), chip...
```
[2] `AMD_2022_10K` [233991, 235686):

```
3)
$
17
$
—
Other comprehensive income (loss)
(38)
(20)
17
Balance, end of period
$
(41)
$
(3)
$
17
Total stockholders' equity
$
54,750
$
7,497
$
5,837
See accompanying notes to consolidated financial statements.
54

Table of Contents
Advanced Micro Devices, Inc.
Consolidated Statements of Cash Flows
Year Ended
December 31,
2022
December 25,
2021
December 26,
2020
(In millions)
Cash flows from operating activities:
Net income
$
1,320
$
3,162
$
2,490
Adjustments to reconcile net income to net cash provided by operating activities:
Depreciation and amortization
4,174
407
312
Stock-based compensation
1,081
379
274
Amortization of debt discount and issuance costs
—
5
14
Amortization of operating lease right-of-use assets
88
56
42
Amortization of inventory fair value adjustment
189
—
—
Loss ...
```
[3] `BESTBUY_2017_10K` [149727, 152045):

```
of Contents
Cash Flows
The following table summarizes our cash flows from operating, investing and financing activities for each of the past three fiscal years ($ in millions):
2017
2016
2015
Total cash provided by (used in):

Operating activities
$
2,545
$
1,322
$
1,935
Investing activities
(887)
(419)
(1,712)
Financing activities
(1,404)
(1,515)
(223)
Effect of exchange rate changes on cash
10
(38)
(52)
Increase (decrease) in cash and cash equivalents
$
264
$
(650)
$
(52)
Operating Activities
The increase in cash provided by operating activities in fiscal 2017 compared to fiscal 2016 was primarily due to the timing of inventory purchasing and payments
and increased earnings. During fiscal 2017 we purchased and paid for inventory later in the Holiday season than in the prior year, disc...
```
[4] `CORNING_2020_10K` [233921, 235751):

```
cash provided by operating activities

2,180

2,031
2,919

Cash Flows from Investing Activities:

Capital expenditures

(1,377)

(1,978)
(2,242)
Acquisitions of businesses, net of cash received

4

(842)
Proceeds from settlement of initial contingent consideration asset

196
Proceeds from sale or disposal of assets

37

Purchase of equipment for related party

(9)
(68)
Sale of equipment for related party

78
19
Realized gains on translated earnings contracts

12

55
108
Other, net

14

(37)
(58)
Net cash used in investing activities

(1,310)

(1,891)
(2,887)

Cash Flows from Financing Activities:

Net repayments of short-term borrowings and current portion of long-term debt

(100)

(300)
(629)
Repayments of long-term debt

(121)

Proceeds from issuance of long-term debt, net

243

1,831...
```

## 2. `fixed_dense_rerank` :: `financebench_id_04254`

- **Question**: Basing your judgments off of the cash flow statement and the income statement, what is American Water Works's FY2021 unadjusted operating income + depreciation and amortization from the cash flow statement (unadjusted EBITDA) in USD millions?
- **Gold Answer**: $1832.00
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The context provides depreciation and amortization from the income statement, but not the cash flow statement.

### Gold Evidence Spans

[1] `AMERICANWATERWORKS_2021_10K` [379244, 380519):

```
le of Contents
American Water Works Company, Inc. and Subsidiary Companies
Consolidated Statements of Operations
(In millions, except per share data)

For the Years Ended December 31,

2021
2020
2019
Operating revenues
$
3,930
$
3,777
$
3,610
Operating expenses:

Operation and maintenance
1,777
1,622
1,544
Depreciation and amortization
636
604
582
General taxes
321
303
280
Other
—
—
(10)
Total operating expenses, net
2,734
2,529
2,396
Operating income
1,196
1,248
1,214
Other income (expense):

Interest expense
(403)
(397)
(386)
Interest income
4
2
4
Non-operating benefit costs, net
78
49
16
Gain or (loss) on sale of businesses
747
—
(44)
Other, net
18
22
29
Total other income (expense)
444
(324)
(381)
Income before income taxes
1,640
924
833
Provision for income taxes
377
215
212
Net in...
```
[2] `AMERICANWATERWORKS_2021_10K` [381463, 384344):

```
le of Contents
American Water Works Company, Inc. and Subsidiary Companies
Consolidated Statements of Cash Flows
(In millions)

For the Years Ended December 31,

2021
2020
2019
CASH FLOWS FROM OPERATING ACTIVITIES

Net income
$
1,263
$
709
$
621
Adjustments to reconcile to net cash flows provided by operating activities:

Depreciation and amortization
636
604
582
Deferred income taxes and amortization of investment tax credits
230
207
208
Provision for losses on accounts receivable
37
34
28
(Gain) or loss on sale of businesses
(747)
—
34
Pension and non-pension postretirement benefits
(41)
(14)
17
Other non-cash, net
(23)
(20)
(41)
Changes in assets and liabilities:

Receivables and unbilled revenues
(74)
(97)
(25)
Pension and non-pension postretirement benefit contributions
(40)
(39)
(...
```

### Packed Context Snippets

[1] `AMERICANWATERWORKS_2021_10K` [379539, 381196):

```
1,622
1,544
Depreciation and amortization
636
604
582
General taxes
321
303
280
Other
—
—
(10)
Total operating expenses, net
2,734
2,529
2,396
Operating income
1,196
1,248
1,214
Other income (expense):

Interest expense
(403)
(397)
(386)
Interest income
4
2
4
Non-operating benefit costs, net
78
49
16
Gain or (loss) on sale of businesses
747
—
(44)
Other, net
18
22
29
Total other income (expense)
444
(324)
(381)
Income before income taxes
1,640
924
833
Provision for income taxes
377
215
212
Net income attributable to common shareholders
$
1,263
$
709
$
621
Basic earnings per share: (a)

Net income attributable to common shareholders
$
6.96
$
3.91
$
3.44
Diluted earnings per share: (a)

Net income attributable to common shareholders
$
6.95
$
3.91
$
3.43
Weighted average common shares outs...
```
[2] `AMERICANWATERWORKS_2022_10K` [372622, 374449):

```
3.91
Weighted average common shares outstanding:

Basic
182
182
181
Diluted
182
182
182
(a)
Amounts may not calculate due to rounding.
The accompanying notes are an integral part of these Consolidated Financial Statements.
81

Table of Contents
American Water Works Company, Inc. and Subsidiary Companies
Consolidated Statements of Comprehensive Income
(In millions)

For the Years Ended December 31,

2022
2021
2020
Net income attributable to common shareholders
$
820
$
1,263
$
709
Other comprehensive income (loss), net of tax:

Change in employee benefit plan funded status, net of tax of $5, $0 and $(4) in
2022, 2021 and 2020, respectively
14
(1)
(12)
Defined benefit pension plan actuarial loss, net of tax of $1, $1 and $1 in 2022,
2021 and 2020, respectively
3
4
3
Unrealized gain (loss) ...
```
[3] `AMERICANWATERWORKS_2021_10K` [385310, 387149):

```
—
—
—
709
Common stock issuances (a)
0.6
—
47
—
—
(0.1)
(10)
37
Net other comprehensive income
—
—
—
—
(13)
—
—
(13)
Dividends ($2.20 declared per common share)
—
—
—
(400)
—
—
—
(400)
Balance as of December 31, 2020
186.5
$
2
$
6,747
$
102
$
(49)
(5.2)
$
(348)
$
6,454
Net income attributable to common shareholders
—
—
—
1,263
—
—
—
1,263
Common stock issuances (a)
0.4
—
34
—
—
(0.1)
(17)
17
Net other comprehensive income
—
—
—
—
4
—
—
4
Dividends ($2.41 declared per common share)
—
—
—
(440)
—
—
—
(440)
Balance as of December 31, 2021
186.9
$
2
$
6,781
$
925
$
(45)
(5.3)
$
(365)
$
7,298
(a)
Includes stock-based compensation, employee stock purchase plan and direct stock reinvestment and purchase plan activity.
The accompanying notes are an integral part of these Consolidated Financial ...
```
[4] `AMERICANWATERWORKS_2021_10K` [381019, 382744):

```
and $1 in 2021, 2020 and 2019, respectively
4
3
4
Foreign currency translation adjustment
—
—
(1)
Unrealized gain (loss) on cash flow hedges, net of tax of $1, $(1) and $(5) in 2021, 2020 and 2019,
respectively
1
(4)
(13)
Net other comprehensive income (loss)
4
(13)
(2)
Comprehensive income attributable to common shareholders
$
1,267
$
696
$
619
The accompanying notes are an integral part of these Consolidated Financial Statements.
85

Table of Contents
American Water Works Company, Inc. and Subsidiary Companies
Consolidated Statements of Cash Flows
(In millions)

For the Years Ended December 31,

2021
2020
2019
CASH FLOWS FROM OPERATING ACTIVITIES

Net income
$
1,263
$
709
$
621
Adjustments to reconcile to net cash flows provided by operating activities:

Depreciation and amortization
...
```

## 3. `fixed_hybrid_no_rerank` :: `financebench_id_00517`

- **Question**: Are there any product categories / service categories that represent more than 20% of Boeing's revenue for FY2022?
- **Gold Answer**: Yes. Boeing has product and service categories that represent more than 20% of Boeing's revenue for FY2022. These categories are Commercial Airplanes which comprises 39% of total revenue, Defence which comprises 35% of total revenue and Services which comprises 26% of total revenue.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context.

### Gold Evidence Spans

[1] `BOEING_2022_10K` [187303, 187745):

```
The Boeing Company and Subsidiaries
Notes to the Consolidated Financial Statements
Summary of Business Segment Data
(Dollars in millions)

Years ended December 31,
2022
2021
2020
Revenues:
Commercial Airplanes
$25,867
$19,493
$16,162
Defense, Space & Security
23,162
26,540
26,257
Global Services
17,611
16,328
15,543
Boeing Capital
199
272
261
Unallocated items, eliminations and other
(231)
(347)
(65)
Total revenues
$66,608
$62,286
$58,158
```

### Packed Context Snippets

[1] `BOEING_2018_10K` [138557, 141381):

```
of the United States do not permit Boeing to provide any services,
parts, or aircraft without a license from OFAC.
Critical Accounting Policies
Accounting for long-term contracts
Substantially all contracts at BDS, certain military derivative aircraft contracts at BCA and certain contracts at BGS are long-term contracts. Our
long-term contracts typically represent a single distinct performance obligation due to the highly interdependent and interrelated nature of the
underlying goods and/or services and the significant service of integration that we provide.
Accounting for long-term contracts involves a judgmental process of estimating the total sales, costs, and profit for each performance obligation.
Cost of sales is recognized as incurred and revenue is determined by adding a proport...
```
[2] `BOEING_2022_10K` [187393, 188977):

```
of Business Segment Data
(Dollars in millions)

Years ended December 31,
2022
2021
2020
Revenues:
Commercial Airplanes
$25,867
$19,493
$16,162
Defense, Space & Security
23,162
26,540
26,257
Global Services
17,611
16,328
15,543
Boeing Capital
199
272
261
Unallocated items, eliminations and other
(231)
(347)
(65)
Total revenues
$66,608
$62,286
$58,158
(Loss)/earnings from operations:
Commercial Airplanes
($2,370)
($6,475)
($13,847)
Defense, Space & Security
(3,544)
1,544
1,539
Global Services
2,727
2,017
450
Boeing Capital
29
106
63
Segment operating loss
(3,158)
(2,808)
(11,795)
Unallocated items, eliminations and other
(1,532)
(1,267)
(2,355)
FAS/CAS service cost adjustment
1,143
1,173
1,383
Loss from operations
(3,547)
(2,902)
(12,767)
Other income, net
1,058
551
447
Interest and debt ...
```
[3] `NIKE_2018_10K` [162897, 165398):

```
KE Direct revenues increased 21%, fueled by
the addition of new stores, comparable store sales growth of 11% and higher digital commerce sales.
The increase in currency-neutral footwear revenue for fiscal 2017 was attributable to growth in all key categories, most notably Running and Sportswear. Unit sales of footwear
increased 9%. Higher ASP per pair contributed approximately 7 percentage points of footwear revenue growth, primarily attributable to higher full-price ASP, in part reflecting
inflationary conditions in certain territories.
Currency-neutral growth in apparel revenue was fueled by increases in all key categories, led by Sportswear and Running. For fiscal 2017, unit sales of apparel increased 3%
and higher ASP per unit contributed approximately 6 percentage points of apparel...
```
[4] `BOEING_2018_10K` [162870, 164356):

```
)
(3,556)
(3,556)
Changes in noncontrolling interests
(1)
(1)
Balance at December 31, 2017
$5,061
$6,804
($43,454)
$49,618
($16,373)
$57
$1,713
Net earnings
10,460
(21)
10,439
Other comprehensive income, net of tax of ($379)
1,290
1,290
Share-based compensation and related dividend equivalents
238
(36)
202
Treasury shares issued for stock options exercised, net
(45)
126
81
Treasury shares issued for other share-based plans, net
(229)
(20)
(249)
Common shares repurchased
(9,000)
(9,000)
Cash dividends declared ($7.19 per share)
(4,101)
(4,101)
Changes in noncontrolling interests
35
35
Balance at December 31, 2018
$5,061
$6,768
($52,348)
$55,941
($15,083)
$71
$410
See Notes to the Consolidated Financial Statements on pages 54 – 113 .
52

Table of Contents
The Boeing Company and Subsidiari...
```

## 4. `fixed_hybrid_rerank` :: `financebench_id_09724`

- **Question**: What is Coca Cola's FY2021 COGS % margin? Calculate what was asked by utilizing the line items clearly shown in the income statement.
- **Gold Answer**: 39.7%
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided text includes Gross Profit and Selling, general and administrative expenses, but does not include Cost of Goods Sold (COGS). Therefore, it is impossible to calculate the COGS % margin.

### Gold Evidence Spans

[1] `COCACOLA_2021_10K` [307121, 308339):

```
COCA-COLA COMPANY AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF INCOME
(In millions except per share data)
Year Ended December 31,
2021
2020
2019
Net Operating Revenues
$
38,655 $
33,014 $
37,266
Cost of goods sold
15,357
13,433
14,619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Col...
```

### Packed Context Snippets

[1] `COCACOLA_2021_10K` [307352, 308962):

```
619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Cola Company
$
9,771 $
7,747 $
8,920
Basic Net Income Per Share
$
2.26 $
1.80 $
2.09
Diluted Net Income Per Share
$
2.25 $
1.79 $
2.07
Average Shares Outstanding — Basic
4,315
4,295
4,276
Effect of dilutive securities
25
28
38
Averag...
```
[2] `COCACOLA_2017_10K` [345385, 346916):

```
of long-term debt
3,298

3,527
Accrued income taxes
410

307
Liabilities held for sale
37

710
Liabilities held for sale — discontinued operations
1,496

—
TOTAL CURRENT LIABILITIES
27,194

26,532
LONG-TERM DEBT
31,182

29,684
OTHER LIABILITIES
8,021

4,081
DEFERRED INCOME TAXES
2,522

3,753
THE COCA-COLA COMPANY SHAREOWNERS' EQUITY

Common stock, $0.25 par value; Authorized — 11,200 shares;
Issued — 7,040 and 7,040 shares, respectively
1,760

1,760
Capital surplus
15,864

14,993
Reinvested earnings
60,430

65,502
Accumulated other comprehensive income (loss)
(10,305)
(11,205)
Treasury stock, at cost — 2,781 and 2,752 shares, respectively
(50,677)
(47,988)
EQUITY ATTRIBUTABLE TO SHAREOWNERS OF THE COCA-COLA COMPANY
17,072

23,062
EQUITY ATTRIBUTABLE TO NONCONTROLLING INTERESTS
1,905

15...
```
[3] `COCACOLA_2021_10K` [313084, 314691):

```
Year
10,025
7,110
6,737
Less: Restricted cash and restricted cash equivalents at end of year
341
315
257
Cash and Cash Equivalents at End of Year
$
9,684 $
6,795 $
6,480
Refer to Notes to Consolidated Financial Statements.
63

THE COCA-COLA COMPANY AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF SHAREOWNERS’ EQUITY
(In millions except per share data)
Year Ended December 31,
2021
2020
2019
Equity Attributable to Shareowners of The Coca-Cola Company

Number of Common Shares Outstanding

Balance at beginning of year
4,302
4,280
4,268
Treasury stock issued to employees related to stock-based compensation plans
23
22
33
Purchases of stock for treasury
—
—
(21)
Balance at end of year
4,325
4,302
4,280
Common Stock
$
1,760 $
1,760 $
1,760
Capital Surplus

Balance at beginning of year
17,601
17,154...
```
[4] `COCACOLA_2017_10K` [612610, 615108):

```
impairment charge related to one
of our international equity method investees. Refer to Note 17.
• Income (loss) from continuing operations before income taxes was reduced by $38 million for Corporate due to the early extinguishment of long-term debt. Refer to
Note 10.
• Income (loss) from continuing operations before income taxes was reduced by $26 million for Corporate due to a charge related to our former German bottling
operations.
• Income (loss) from continuing operations before income taxes was increased by $25 million for Corporate due to Coca‐Cola FEMSA, an equity method investee, issuing
additional shares of its stock during the period at a per share amount greater than the carrying value of the Company's per share investment.
In 2016, the results of our operating segments wer...
```

## 5. `structure_dense_no_rerank` :: `financebench_id_04417`

- **Question**: What is the year end FY2019 total amount of inventories for Best Buy? Answer in USD millions. Base your judgments on the information provided primarily in the balance sheet.
- **Gold Answer**: $5409.00
- **Model Answer**: $8,870 million

### Gold Evidence Spans

[1] `BESTBUY_2019_10K` [193403, 194934):

```
d Balance Sheets
$ in millions, except per share and share amounts
February 2, 2019
February 3, 2018
Assets

Current assets

Cash and cash equivalents
$
1,980
$
1,101
Short-term investments
—
2,032
Receivables, net
1,015
1,049
Merchandise inventories
5,409
5,209
Other current assets
466
438
Total current assets
8,870
9,829
Property and equipment

Land and buildings
637
623
Leasehold improvements
2,119
2,327
Fixtures and equipment
5,865
5,410
Property under capital and financing leases
579
340
Gross property and equipment
9,200
8,700
Less accumulated depreciation
6,690
6,279
Net property and equipment
2,510
2,421
Goodwill
915
425
Other assets
606
374
Total assets
$
12,901
$
13,049
Liabilities and equity

Current liabilities

Accounts payable
$
5,257
$
4,873
Unredeemed gift card liabiliti...
```

### Packed Context Snippets

[1] `NIKE_2018_10K` [276946, 277267):

```
Consolidated Balance Sheets. The remaining provisions of the standard are not expected to have a material impact on the Company’s Consolidated Financial Statements.
NOTE 2 — Inventories
Inventory balances of $5,261 million and $5,055 million at May 31, 2018 and 2017 , respectively, were substantially all finished goods.
```
[2] `KRAFTHEINZ_2019_10K` [273406, 273808):

```
Note 7. Inventories
Inventories consisted of the following (in millions):

December 28, 2019 December 29, 2018
Packaging and ingredients
$
511 $
510
Work in process
364
343
Finished product
1,846
1,814
Inventories
$
2,721 $
2,667
At December 28, 2019 and December 29, 2018, inventories excluded amounts classified as held for sale. See Note 4, Acquisitions and Divestitures, for
additional information.
```
[3] `NIKE_2019_10K` [263596, 263789):

```
2019 FORM 10-K 63

Table of Contents
NOTE 2 — INVENTORIES
Inventory balances of $5,622 million and $5,261 million at May 31, 2019 and 2018 , respectively, were substantially all finished goods.
```
[4] `BESTBUY_2017_10K` [287627, 288717):

```
The following table provides a reconciliation of the components of accumulated other comprehensive income, net of tax, attributable to Best Buy Co., Inc.
shareholders for fiscal 2017 , 2016 , and 2015 , respectively ($ in millions):
Foreign Currency
Translation
Available-For-Sale
Investments (1)
Total
Balances at February 1, 2014
$
485
$
7
$
492
Foreign currency translation adjustments
(103)
—
(103)
Unrealized gains on available-for-sale investments
—
(3)
(3)
Reclassification of losses on available-for-sale investments into earnings
—
(4)
(4)
Balances at January 31, 2015
382
—
382
Foreign currency translation adjustments
(44)
—
(44)
Reclassification of foreign currency translation adjustments into earnings due to sale
of business
(67)
—
(67)
Balances at January 30, 2016
271
—
271
Foreig...
```
[5] `PFIZER_2021_10K` [463730, 464629):

```
Note 8. Other Financial Information
A. Inventories
The following summarizes the components of Inventories:
As of December 31,
(MILLIONS)
2021
2020
Finished goods
$
3,641
$
2,867
Work in process
4,424
4,436
Raw materials and supplies
994
716
Inventories
$
9,059
$
8,020
Noncurrent inventories not included above
$
939
$
890
The change from December 31, 2020 reflects increases for certain products, including inventory build for new product launches (primarily Comirnaty), network strategy and supply recovery, partially offset by decreases
due to market demand.
Included in Other noncurrent assets. There are no recoverability issues for these amounts.
B. Other Current Liabilities
Other current liabilities includes, among other things, amounts payable to BioNTech for the gross profit split for ...
```
[6] `BESTBUY_2024Q2_10Q` [5027, 6609):

```
Table of Contents
PART I — FINANCIAL INFORMATION
Item 1. Financial Statements
Condensed Consolidated Balance Sheets
$ in millions, except per share amounts (unaudited)

July 29, 2023

January 28, 2023

July 30, 2022
Assets

Current assets

Cash and cash equivalents
$
1,093 $
1,874 $
840
Receivables, net

856
1,141
840
Merchandise inventories

5,651
5,140
6,043
Other current assets

704

647

621
Total current assets

8,304

8,802

8,344
Property and equipment, net

2,305
2,352
2,319
Operating lease assets

2,813
2,746
2,796
Goodwill

1,383
1,383
1,385
Other assets

513
520
575
Total assets
$
15,318 $
15,803 $
15,419

Liabilities and equity

Current liabilities

Accounts payable
$
5,471 $
5,687 $
5,406
Unredeemed gift card liabilities

250

274

273
Deferred revenue

996
1,116
1,133
Accr...
```
[7] `BESTBUY_2019_10K` [193374, 195010):

```
Table of Contents
Consolidated Balance Sheets
$ in millions, except per share and share amounts
February 2, 2019
February 3, 2018
Assets

Current assets

Cash and cash equivalents
$
1,980
$
1,101
Short-term investments
—
2,032
Receivables, net
1,015
1,049
Merchandise inventories
5,409
5,209
Other current assets
466
438
Total current assets
8,870
9,829
Property and equipment

Land and buildings
637
623
Leasehold improvements
2,119
2,327
Fixtures and equipment
5,865
5,410
Property under capital and financing leases
579
340
Gross property and equipment
9,200
8,700
Less accumulated depreciation
6,690
6,279
Net property and equipment
2,510
2,421
Goodwill
915
425
Other assets
606
374
Total assets
$
12,901
$
13,049
Liabilities and equity

Current liabilities

Accounts payable
$
5,257
$
4,873
U...
```

## 6. `structure_dense_rerank` :: `financebench_id_04412`

- **Question**: We need to calculate a reasonable approximation (or exact number if possible) of a financial metric. Basing your judgment by information plainly provided in the balance sheet and the P&L statement, what is Lockheed Martin's FY2020 asset turnover ratio? Asset turnover ratio is defined as: FY2020 revenue / (average total assets between FY2019 and FY2020). Round your answer to two decimal places.
- **Gold Answer**: 1.33
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context includes balance sheet data but does not contain revenue information, which is necessary to calculate the asset turnover ratio.

### Gold Evidence Spans

[1] `LOCKHEEDMARTIN_2020_10K` [316656, 317984):

```
able of Contents
Lockheed Martin Corporation
Consolidated Statements of Earnings
(in millions, except per share data)

Years Ended December 31,
2020
2019
2018
Net sales
Products
$
54,928
$
50,053
$
45,005
Services
10,470
9,759
8,757
Total net sales
65,398
59,812
53,762
Cost of sales
Products
(48,996)
(44,589)
(40,293)
Services
(9,371)
(8,731)
(7,738)
Severance charges
(27)
—
(96)
Other unallocated, net
1,650
1,875
1,639
Total cost of sales
(56,744)
(51,445)
(46,488)
Gross profit
8,654
8,367
7,274
Other (expense) income, net
(10)
178
60
Operating profit
8,644
8,545
7,334
Interest expense
(591)
(653)
(668)
Other non-operating income (expense), net
182
(651)
(828)
Earnings from continuing operations before income taxes
8,235
7,241
5,838
Income tax expense
(1,347)
(1,011)
(792)
Net earnings...
```
[2] `LOCKHEEDMARTIN_2020_10K` [318826, 320231):

```
e of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2020
2019
Assets
Current assets
Cash and cash equivalents
$
3,160
$
1,514
Receivables, net
1,978
2,337
Contract assets
9,545
9,094
Inventories
3,545
3,619
Other current assets
1,150
531
Total current assets
19,378
17,095
Property, plant and equipment, net
7,213
6,591
Goodwill
10,806
10,604
Intangible assets, net
3,012
3,213
Deferred income taxes
3,475
3,319
Other noncurrent assets
6,826
6,706
Total assets
$
50,710
$
47,528
Liabilities and equity
Current liabilities
Accounts payable
$
880
$
1,281
Contract liabilities
7,545
7,054
Salaries, benefits and payroll taxes
3,163
2,466
Current maturities of long-term debt
500
1,250
Other current liabilities
1,845
1,921
Total current...
```

### Packed Context Snippets

[1] `BESTBUY_2019_10K` [203321, 204741):

```
("GAAP") requires us to make estimates and
assumptions. These estimates and assumptions affect the reported amounts in the consolidated financial statements, as well as the disclosure of contingent
liabilities. Future results could be materially affected if actual results were to differ from these estimates and assumptions.
Fiscal Year
Our fiscal year ends on the Saturday nearest the end of January. Fiscal 2019 and fiscal 2017 included 52 weeks and fiscal 2018 included 53 weeks, with the
additional week occurring in the fourth quarter.
Unadopted Accounting Pronouncements
In February 2016, the Financial Accounting Standards Board ("FASB") issued Accounting Standards Update ("ASU") 2016-02, Leases , which will require the
recognition of right-of-use ("ROU") assets and lease liabilities on...
```
[2] `BESTBUY_2017_10K` [161642, 163430):

```
Table of Contents
Other Financial Measures
Our current ratio, calculated as current assets divided by current liabilities, was 1.5 as of January 28, 2017, compared to 1.4 at the end of fiscal 2016. The higher
current ratio in fiscal 2017 was driven by an increase in cash and short-term investments, related to our higher earnings, and a decrease in current portion of long-
term debt related to the payment of our 2016 Notes, partially offset by an increase in accounts payable related to the timing of our inventory purchases.
Our debt to earnings ratio was 1.1 as of January 28, 2017 , compared to 2.1 as of January 30, 2016 , due to higher earnings in the current year and a reduction in
debt related to the payment of our 2016 Notes. Our non-GAAP debt to EBITDAR ratio, which includes capital...
```
[3] `LOCKHEEDMARTIN_2020_10K` [318822, 320231):

```
Table of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2020
2019
Assets
Current assets
Cash and cash equivalents
$
3,160
$
1,514
Receivables, net
1,978
2,337
Contract assets
9,545
9,094
Inventories
3,545
3,619
Other current assets
1,150
531
Total current assets
19,378
17,095
Property, plant and equipment, net
7,213
6,591
Goodwill
10,806
10,604
Intangible assets, net
3,012
3,213
Deferred income taxes
3,475
3,319
Other noncurrent assets
6,826
6,706
Total assets
$
50,710
$
47,528
Liabilities and equity
Current liabilities
Accounts payable
$
880
$
1,281
Contract liabilities
7,545
7,054
Salaries, benefits and payroll taxes
3,163
2,466
Current maturities of long-term debt
500
1,250
Other current liabilities
1,845
1,921
Total cur...
```
[4] `LOCKHEEDMARTIN_2022_10K` [301339, 302653):

```
Table of Contents
64

Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2022
2021
Assets
Current assets
Cash and cash equivalents
$
2,547 $
3,604
Receivables, net

2,505
1,963
Contract assets

12,318
10,579
Inventories

3,088
2,981
Other current assets

533
688
Total current assets

20,991
19,815
Property, plant and equipment, net

7,975
7,597
Goodwill

10,780
10,813
Intangible assets, net

2,459
2,706
Deferred income taxes

3,744
2,290
Other noncurrent assets

6,931
7,652
Total assets
$
52,880 $
50,873
Liabilities and equity
Current liabilities
Accounts payable
$
2,117 $
780
Salaries, benefits and payroll taxes

3,075
3,108
Contract liabilities

8,488
8,107
Other current liabilities

2,207
2,002
Total current liabilities

15,887
13,99...
```
[5] `LOCKHEEDMARTIN_2021_10K` [311250, 312655):

```
Table of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2021
2020
Assets
Current assets
Cash and cash equivalents
$
3,604
$
3,160
Receivables, net
1,963
1,978
Contract assets
10,579
9,545
Inventories
2,981
3,545
Other current assets
688
1,150
Total current assets
19,815
19,378
Property, plant and equipment, net
7,597
7,213
Goodwill
10,813
10,806
Intangible assets, net
2,706
3,012
Deferred income taxes
2,290
3,475
Other noncurrent assets
7,652
6,826
Total assets
$
50,873
$
50,710
Liabilities and equity
Current liabilities
Accounts payable
$
780
$
880
Salaries, benefits and payroll taxes
3,108
3,163
Contract liabilities
8,107
7,545
Current maturities of long-term debt
6
500
Other current liabilities
1,996
1,845
Total current ...
```

## 7. `fixed_dense_rerank` :: `financebench_id_04660`

- **Question**: Considering the data in the balance sheet, what is Block's (formerly known as Square) FY2016 working capital ratio? Define working capital ratio as total current assets divided by total current liabilities. Round your answer to two decimal places.
- **Gold Answer**: 1.73
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context does not contain the total current assets and total current liabilities for FY2016.

### Gold Evidence Spans

[1] `BLOCK_2016_10K` [237309, 239254):

```
HEETS
(In thousands, except share and per share data)
December 31,
2016
2015
Assets
Current assets:
Cash and cash equivalents
$
452,030
$
461,329
Short-term investments
59,901
—
Restricted cash
22,131
13,537
Settlements receivable
321,102
142,727
Customer funds held
43,574
9,446
Loans held for sale
42,144
604
Merchant cash advance receivable, net
4,212
36,473
Other current assets
56,331
41,447
Total current assets
1,001,425
705,563
Property and equipment, net
88,328
87,222
Goodwill
57,173
56,699
Acquired intangible assets, net
19,292
26,776
Long-term investments
27,366
—
Restricted cash
14,584
14,686
Other assets
3,194
3,826
Total assets
$
1,211,362
$
894,772
Liabilities and Stockholders’ Equity
Current liabilities:
Accounts payable
$
12,602
$
18,869
Customers payable
388,058
215,365
Cu...
```

### Packed Context Snippets

[1] `MICROSOFT_2016_10K` [199624, 201170):

```
456

(1,120)
Inventories

600

(272)

(161)
Other current assets

(1,167)

62

(29)
Other long-term assets

(41)

346

(628)
Accounts payable

88

(1,054)

473
Other current liabilities

(260)

(624)

1,075
Other long-term liabilities

(766)

1,599

1,014

Net cash from operations

33,325

29,668

32,502

Financing

Proceeds from issuance of short-term debt, maturities of 90 days or less, net

7,195

4,481

500
Proceeds from issuance of debt

13,884

10,680

10,350
Repayments of debt

(2,796)

(1,500)

(3,888)
Common stock issued

668

634

607
Common stock repurchased

(15,969)

(14,443)

(7,316)
Common stock cash dividends paid

(11,006)

(9,882)

(8,879)
Other

(369)

362

(39)

Net cash used in financing

(8,393)

(9,668)

(8,665)

Investing

Additions to property and equipment

(8,...
```
[2] `BLOCK_2016_10K` [247242, 249285):

```
initial public offering
(5,530)
—
—
Proceeds from debt
—
—
30,000
Principal payments on debt
—
(30,000)
—
Payments of debt issuance costs
—
(1,387)
—
Principal payments on capital lease obligation
(168)
—
—
Proceeds from issuances of common stock from the exercise of options and employee stock purchase plan
96,439
13,840
14,056
Excess tax benefit from share-based payment award
—
1,101
1,348
Net cash provided by financing activities
90,741
264,763
194,152
Effect of foreign exchange rate on cash and cash equivalents
(438)
(1,776)
(1,080)

73

Net increase (decrease) in cash and cash equivalents
(9,299)
239,014
56,139
Cash and cash equivalents, beginning of the year
461,329
222,315
166,176
Cash and cash equivalents, end of the year
$
452,030
$
461,329
$
222,315
See accompanying notes to co...
```
[3] `BLOCK_2016_10K` [236919, 238587):

```
related consolidated statements of operations, comprehensive loss,
stockholders’ equity, and cash flows for each of the years in the three-year period ended December 31, 2016 , and our report dated February 24, 2017 expressed an
unqualified opinion on those consolidated financial statements.
/s/ KPMG LLP
San Francisco, California
February 24, 2017
67

SQUARE, INC.
CONSOLIDATED BALANCE SHEETS
(In thousands, except share and per share data)
December 31,
2016
2015
Assets
Current assets:
Cash and cash equivalents
$
452,030
$
461,329
Short-term investments
59,901
—
Restricted cash
22,131
13,537
Settlements receivable
321,102
142,727
Customer funds held
43,574
9,446
Loans held for sale
42,144
604
Merchant cash advance receivable, net
4,212
36,473
Other current assets
56,331
41,447
Total curre...
```
[4] `3M_2023Q2_10Q` [275557, 277851):

```
. 3M believes net debt is meaningful to investors as 3M considers net debt and its
components to be important indicators of liquidity and financial position. The following table provides net debt as of June 30, 2023 and December 31, 2022.
(Millions)
June 30, 2023
December 31, 2022
Change
Total debt
$
15,987
$
15,939
$
48
Less: Cash, cash equivalents and marketable securities
4,337
3,916
421
Net debt (non-GAAP measure)
$
11,650
$
12,023
$
(373)
Refer to the preceding Total Debt and Cash, Cash Equivalents and Marketable Securities sections for additional details.
Balance Sheet:
3M’s strong balance sheet and liquidity provide the Company with significant flexibility to fund its numerous opportunities going forward. The Company will continue to
invest in its operations to drive growth, incl...
```

## 8. `fixed_hybrid_no_rerank` :: `financebench_id_00705`

- **Question**: By how much did Pepsico increase its unsecured five year revolving credit agreement on May 26, 2023?
- **Gold Answer**: $400,000,000 increase.
- **Model Answer**: The 2023 Five Year Credit Agreement enables PepsiCo to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros. PepsiCo may also increase the commitments under the 2023 Five Year Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or Euros.

### Gold Evidence Spans

[1] `PEPSICO_2023_8K_dated-2023-05-30` [4996, 7136):

```
ective May 26, 2023, PepsiCo terminated the $3,800,000,000 five year unsecured revolving credit agreement, dated as of May 27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,0...
```

### Packed Context Snippets

[1] `PEPSICO_2023_8K_dated-2023-05-30` [5119, 7350):

```
27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,000 swing line
subfacility for Euro-denominated borrowings permitted to be borrowed on a same day basis, subject to customar...
```
[2] `PEPSICO_2023_8K_dated-2023-05-30` [3215, 5362):

```
.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 364 day unsecured revolving credit agreement (the “2023 364 Day Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 364 Day Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, subject to customary terms and conditions,
and expires on May 24, 2024. PepsiCo may also, upon the agreement of either the then existing lenders or of additional banks not currently party to the
2023 364 Day Credit Agreement, increase the commitments under the 2023 364 Day Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or
Euros. PepsiCo may request renewal of the 2023 364 Day Credit Agreement ...
```
[3] `PEPSICO_2023_8K_dated-2023-05-30` [7042, 8863):

```
, in commercial banking and/or investment banking transactions with PepsiCo and its affiliates.

The foregoing descriptions of the 2023 364 Day Credit Agreement and 2023 Five Year Credit Agreement do not purport to be complete and are
qualified in their entirety by reference to the full text of the 2023 364 Day Credit Agreement and the 2023 Five Year Credit Agreement, as applicable,
which are filed as Exhibits 99.1 and 99.2 to this Current Report on Form 8-K and incorporated by reference herein.

1

Item 9.01.
Financial Statements and Exhibits.

(d) Exhibits

99.1
364 Day Credit Agreement, dated as of May 26, 2023, among PepsiCo, as borrower, the lenders named therein, and Citibank, N.A., as
administrative agent.

99.2
Five Year Credit Agreement, dated as of May 26, 2023, among PepsiCo,...
```
[4] `PEPSICO_2023_8K_dated-2023-05-30` [1659, 3430):

```
Nasdaq Stock Market LLC
0.875% Senior Notes due 2028

PEP28

The Nasdaq Stock Market LLC
0.500% Senior Notes due 2028

PEP28a

The Nasdaq Stock Market LLC
3.200% Senior Notes due 2029

PEP29

The Nasdaq Stock Market LLC
1.125% Senior Notes due 2031

PEP31

The Nasdaq Stock Market LLC
0.400% Senior Notes due 2032

PEP32

The Nasdaq Stock Market LLC
0.750% Senior Notes due 2033

PEP33

The Nasdaq Stock Market LLC
3.550% Senior Notes due 2034

PEP34

The Nasdaq Stock Market LLC
0.875% Senior Notes due 2039

PEP39

The Nasdaq Stock Market LLC
1.050% Senior Notes due 2050

PEP50

The Nasdaq Stock Market LLC

Indicate by check mark whether the registrant is an emerging growth company as defined in Rule 405 of the Securities Act of 1933 (§230.405 of this
chapter) or Rule 12b-2 of the Securitie...
```

## 9. `fixed_hybrid_rerank` :: `financebench_id_03471`

- **Question**: By drawing conclusions from the information stated only in the statement of financial position, what is General Mills's FY2020 working capital ratio? Define working capital ratio as total current assets divided by total current liabilities. Round your answer to two decimal places.
- **Gold Answer**: 0.68
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context includes consolidated balance sheets for General Mills for May 31, 2020, and May 26, 2019. It does not include a working capital ratio.

### Gold Evidence Spans

[1] `GENERALMILLS_2020_10K` [184003, 185484):

```
50

Consolidated Balance Sheets
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except Par Value)
May 31, 2020
May 26, 2019
ASSETS
Current assets:
Cash and cash equivalents
$
1,677.8
$
450.0
Receivables

1,615.1
1,679.7
Inventories

1,426.3
1,559.3
Prepaid expenses and other current assets

402.1
497.5
Total current assets

5,121.3
4,186.5
Land, buildings, and equipment

3,580.6
3,787.2
Goodwill

13,923.2
13,995.8
Other intangible assets

7,095.8
7,166.8
Other assets

1,085.8
974.9
Total assets
$
30,806.7
$
30,111.2
LIABILITIES AND EQUITY

Current liabilities:

Accounts payable
$
3,247.7
$
2,854.1
Current portion of long-term debt

2,331.5
1,396.5
Notes payable

279.0
1,468.7
Other current liabilities

1,633.3
1,367.8
Total current liabilities

7,491.5
7,087.1
Long-term debt

10,929....
```

### Packed Context Snippets

[1] `BESTBUY_2023_10K` [139976, 142163):

```
-term capital allocation strategy is to first fund operations and investments in growth and then return excess cash over
time to shareholders through dividends and share repurchases while maintaining investment-grade credit metrics. Our share repurchase plans are evaluated on
an ongoing basis, considering factors such as our financial condition and cash flows, our economic outlook, the impact of tax laws, our liquidity needs, and the
health and stability of global credit markets. The timing and amount of future repurchases may vary depending on such factors.
On February 28, 2022, our Board approved a new $5.0 billion share repurchase program, which replaced the $5.0 billion share repurchase program authorized
on February 16, 2021. There is no expiration date governing the period over wh...
```
[2] `GENERALMILLS_2020_10K` [183658, 185022):

```
(loss) income, net of tax

(308.5)
(240.6)
183.4
Total comprehensive income
1,902.3
1,545.6
2,346.4
Comprehensive income (loss) attributable to redeemable and noncontrolling interests
10.1
(10.7)
70.5
Comprehensive income attributable to General Mills
$
1,892.2
$
1,556.3
$
2,275.9
See accompanying notes to consolidated financial statements.

50

Consolidated Balance Sheets
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except Par Value)
May 31, 2020
May 26, 2019
ASSETS
Current assets:
Cash and cash equivalents
$
1,677.8
$
450.0
Receivables

1,615.1
1,679.7
Inventories

1,426.3
1,559.3
Prepaid expenses and other current assets

402.1
497.5
Total current assets

5,121.3
4,186.5
Land, buildings, and equipment

3,580.6
3,787.2
Goodwill

13,923.2
13,995.8
Other intangible assets

7,095.8...
```
[3] `GENERALMILLS_2020_10K` [184850, 186234):

```
Other liabilities

1,545.0
1,448.9
Total liabilities

21,912.6
22,191.8
Redeemable interest

544.6
551.7
Stockholders' equity:

Common stock, 754.6 shares issued, $0.10 par value

75.5
75.5
Additional paid-in capital

1,348.6
1,386.7
Retained earnings

15,982.1
14,996.7
Common stock in treasury, at cost, shares of 144.8 and 152.7

(6,433.3)
(6,779.0)
Accumulated other comprehensive loss

(2,914.4)
(2,625.4)
Total stockholders' equity

8,058.5
7,054.5
Noncontrolling interests

291.0
313.2
Total equity

8,349.5
7,367.7
Total liabilities and equity
$
30,806.7
$
30,111.2
See accompanying notes to consolidated financial statements.

51

Consolidated Statements of Total Equity and Redeemable Interest
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except per Share Data)
Fiscal Year
2020
20...
```
[4] `CORNING_2021_10K` [145017, 147145):

```
.

Refer to Note 13 (Employee Retirement Plans) to the consolidated financial statements for additional information.

Key Balance Sheet Data

Balance sheet and working capital measures are provided in the following table (in millions):

December 31,

2021

2020

Working capital
$
2,853 $
4,237
Current ratio

1.6:1
2.1:1
Trade accounts receivable, net of doubtful accounts
$
2,004 $
2,133
Days sales outstanding

49
57
Inventories
$
2,481 $
2,438
Inventory turns

3.7
3.2
Days payable outstanding (1)

50
44
Long-term debt
$
6,989 $
7,816
Total debt
$
7,044 $
7,972
Total debt to total capital

36%
37%

(1)
Includes trade payables only.

Management Assessment of Liquidity

We ended 2021 with $2.1 billion of cash and cash equivalents. Our cash and cash equivalents are held in various locations...
```

## 10. `structure_hybrid_no_rerank` :: `financebench_id_04302`

- **Question**: We need to calculate a reasonable approximation (or exact number if possible) of a financial metric. Basing your judgment by information plainly provided in the statement of income, what is Nike's three year average of cost of goods sold as a % of revenue from FY2016 to FY2018? Answer in units of percents and round to one decimal place.
- **Gold Answer**: 55.1%
- **Model Answer**: Here's the calculation of Nike's three-year average cost of goods sold as a percentage of revenue from FY2016 to FY2018, based solely on the provided text:

1.  **FY2016:** Cost of Sales = $17,405 million, Revenue = $32,376 million.  Percentage = ($17,405 / $32,376) * 100 = 53.9%
2.  **FY2017:** Cost of Sales = $19,038 million, Revenue = $34,350 million. Percentage = ($19,038 / $34,350) * 100 = 55.5%
3.  **FY2018:** Cost of Sales = $20,441 million, Revenue = $36,397 million. Percentage = ($20,441 / $36,397) * 100 = 56.3%

Average = (53.9% + 55.5% + 56.3%) / 3 = 55.2%

Answer: 55.2

### Gold Evidence Spans

[1] `NIKE_2018_10K` [234244, 235075):

```
Table of Contents
NIKE, Inc. Consolidated Statements of Income

Year Ended May 31,
(In millions, except per share data)
2018
2017
2016
Revenues
$
36,397
$
34,350
$
32,376
Cost of sales
20,441
19,038
17,405
Gross profit
15,956
15,312
14,971
Demand creation expense
3,577
3,341
3,278
Operating overhead expense
7,934
7,222
7,191
Total selling and administrative expense
11,511
10,563
10,469
Interest expense (income), net
54
59
19
Other expense (income), net
66
(196)
(140)
Income before income taxes
4,325
4,886
4,623
Income tax expense
2,392
646
863
NET INCOME
$
1,933
$
4,240
$
3,760
Earnings per common share:
Basic
$
1.19
$
2.56
$
2.21
Diluted
$
1.17
$
2.51
$
2.16
Dividends declared per common share
$
0.78
$
0.70
$
0.62
The accompanying Notes to the Consolidated Financial Statements are an i...
```

### Packed Context Snippets

[1] `JPMORGAN_2022_10K` [1446589, 1448944):

```
Calculation of Performance Ranking
For purposes of the Performance Ranking, the ranking of the Firm and of each Performance Company for the Performance Period
shall be determined and calculated by the Calculation Agent, using the definitions of “Average Tangible Common Equity” (if otherwise
applicable), “Calculated PSUs”, “Firm Reported ROTCE”, “Performance Table” (including its footnote) and “ROTCE” as set forth in the
“Definitions” section of these terms and conditions. See section captioned “Definitions”. Except for Firm Reported ROTCE,
calculations will be expressed as a decimal to the second place (i.e. xx.yy%), rounded to the nearest hundredth. See section
captioned, “Definitions--Performance Table” in the event of a tie. All performance based calculations as set forth herein are ...
```
[2] `NIKE_2018_10K` [143284, 145376):

```
TOTAL NIKE, INC. REVENUES
$
36,397
$
34,350
6 %
4 %
$
32,376
6%
8%
(1)
Certain prior year amounts have been reclassified to conform to fiscal 2018 presentation. This includes reclassified operating segment data to reflect the changes in the
Company ’ s operating structure, which became effective June 1, 2017. These changes had no impact on previously reported consolidated results of operations or
shareholders’ equity.
(2)
The percent change has been calculated using actual exchange rates in use during the comparative prior year period to enhance the visibility of the underlying business
trends excluding the impact of translation arising from foreign currency exchange rate fluctuations, which is considered a non-GAAP financial measure.
(3)
Global Brand Divisions revenues are primarily at...
```
[3] `JPMORGAN_2022_10K` [1448945, 1451398):

```
Additionally, the Committee may, in its sole discretion, make such assessment of your qualitative performance based on your
performance during the entire three year Performance Period and apply the Qualitative Performance Factor to the entire number of
PSUs determined under section captioned “Number of Performance Share Units at End of the Performance Period”. In the case of a
Qualitative Performance Factor of 0%, the award would be cancelled.
The assessment will have regard to feedback solicited from the Chair of the UK Remuneration Committee to incorporate qualitative
performance against local regulatory responsibilities as a “Senior Manager” of the relevant CIB UK-regulated entities.
The Qualitative Performance Factor shall only be applied, if applicable, in respect of a period of yo...
```
[4] `NIKE_2019_10K` [216096, 216662):

```
2019 FORM 10-K 49

Table of Contents
NIKE, INC.
CONSOLIDATED STATEMENTS OF INCOME
YEAR ENDED MAY 31,
(In millions, except per share data)
2019
2018
2017
Revenues
$
39,117
$
36,397
$
34,350
Cost of sales
21,643
20,441
19,038
Gross profit
17,474
15,956
15,312
Demand creation expense
3,753
3,577
3,341
Operating overhead expense
8,949
7,934
7,222
Total selling and administrative expense
12,702
11,511
10,563
Interest expense (income), net
49
54
59
Other (income) expense, net
(78)
66
(196)
Income before income taxes
4,801
4,325
4,886
Income tax expense
772
2,392
646
```
[5] `NIKE_2018_10K` [234244, 234793):

```
Table of Contents
NIKE, Inc. Consolidated Statements of Income

Year Ended May 31,
(In millions, except per share data)
2018
2017
2016
Revenues
$
36,397
$
34,350
$
32,376
Cost of sales
20,441
19,038
17,405
Gross profit
15,956
15,312
14,971
Demand creation expense
3,577
3,341
3,278
Operating overhead expense
7,934
7,222
7,191
Total selling and administrative expense
11,511
10,563
10,469
Interest expense (income), net
54
59
19
Other expense (income), net
66
(196)
(140)
Income before income taxes
4,325
4,886
4,623
Income tax expense
2,392
646
863
```

## 11. `structure_hybrid_rerank` :: `financebench_id_01487`

- **Question**: Did JnJ's net earnings as a percent of sales increase in Q2 of FY2023 compared to Q2 of FY2022?
- **Gold Answer**: Yes, net earnings as a percent of sales increased from 20% in Q2 of FY2022 to 20.1% in Q2 of FY2023.
- **Model Answer**: Yes, JnJ's net earnings as a percent of sales increased in Q2 of FY2023 compared to Q2 of FY2022.

Here's the breakdown from the provided context:

*   **Q2 2023:** Net earnings were $5,076 million, representing 10.1% of sales of $50,276 million.
*   **Q2 2022:** Net earnings were $9,963 million, representing 21.0% of sales of $47,446 million.

### Gold Evidence Spans

[1] `JOHNSON_JOHNSON_2023Q2_EARNINGS` [18438, 19260):

```
Johnson & Johnson and Subsidiaries

Condensed Consolidated Statement of Earnings

(Unaudited; in Millions Except Per Share Figures)
Percent
Percent
Percent
Increase
Amount
to Sales
Amount
to Sales
(Decrease)
Sales to customers
25,530
$
100.0

24,020
$
100.0

6.3
Cost of products sold
8,212

32.2

7,919

33.0

3.7
Gross Profit
17,318

67.8

16,101

67.0

7.6
Selling, marketing and administrative expenses
6,665

26.1

6,226

25.9

7.1
Research and development expense
3,829

15.0

3,703

15.4

3.4
Interest (income) expense, net
(23)

(0.1)

(26)

(0.1)

Other (income) expense, net*
(60)

(0.2)

273

1.1

Restructuring
145

0.5

85

0.4

Earnings before provision for taxes on income
6,762

26.5

5,840

24.3

15.8
Provision for taxes on income
1,618

6.4

1,026

4.3

57.7
Net earnings
5,144
...
```

### Packed Context Snippets

[1] `JOHNSON_JOHNSON_2023Q2_EARNINGS` [0, 1153):

```
FOR IMMEDIATE RELEASE

• 2023 Second-Quarter reported sales growth of 6.3% to $25.5 Billion with operational growth of 7.5%* and
adjusted operational growth of 6.2%*. Operational growth excluding COVID-19 Vaccine of 8.9%*
• Earnings per share (EPS) of $1.96 increasing 8.9% and adjusted EPS of $2.80 increasing by 8.1%*
• Company is increasing 2023 full-year guidance midpoints for adjusted operational sales excluding
COVID-19 Vaccine and adjusted operational EPS
• Johnson & Johnson intends to "split off" Kenvue shares through an exchange offer as the form of its
next step in the separation, subject to market conditions
New Brunswick, N.J. (July 20, 2023) – Johnson & Johnson (NYSE: JNJ) today announced results for second-
quarter 2023. “Our robust performance in the second quarter and firs...
```
[2] `MICROSOFT_2023_10K` [159085, 161342):

```
As a result, we recorded a $1.2 billion charge in the second quarter of fiscal year 2023 (“Q2 charge”),
which included employee severance expenses of $800 million, impairment charges resulting from changes to our hardware portfolio, and costs related to
lease consolidation activities. First, we reduced our overall workforce by approximately 10,000 jobs through the third quarter of fiscal year 2023 related to
the Q2 charge, which represents less than 5% of our total employee base. While we eliminated roles in some areas, we will continue to hire in key
strategic areas. Second, we are allocating both our capital and talent to areas of secular growth and long-term competitiveness, while divesting in other
areas. Third, we are consolidating our leases to create higher density across our wor...
```
[3] `JOHNSON_JOHNSON_2023Q2_EARNINGS` [19722, 20879):

```
SECOND QUARTER
2023
2022
* Fiscal second quarter Other (income) expense, net includes $37 million related to the Company's 10.4% non-controlling interest in Kenvue, Inc. from the time of the initial public
offering on May 8, 2023 through the end of the fiscal second quarter.

Johnson & Johnson and Subsidiaries

Condensed Consolidated Statement of Earnings

(Unaudited; in Millions Except Per Share Figures)
Percent
Percent
Percent
Increase
Amount
to Sales
Amount
to Sales
(Decrease)
Sales to customers
50,276
$
100.0

47,446
$
100.0

6.0
Cost of products sold
16,607

33.0

15,517

32.7

7.0
Gross Profit
33,669

67.0

31,929

67.3

5.4
Selling, marketing and administrative expenses
12,803

25.5

12,164

25.6

5.3
Research and development expense
7,392

14.7

7,165

15.1

3.2
In-process resea...
```
[4] `JOHNSON_JOHNSON_2023Q2_EARNINGS` [18396, 19721):

```
SECOND QUARTER
SIX MONTHS
Percent Change

Johnson & Johnson and Subsidiaries

Condensed Consolidated Statement of Earnings

(Unaudited; in Millions Except Per Share Figures)
Percent
Percent
Percent
Increase
Amount
to Sales
Amount
to Sales
(Decrease)
Sales to customers
25,530
$
100.0

24,020
$
100.0

6.3
Cost of products sold
8,212

32.2

7,919

33.0

3.7
Gross Profit
17,318

67.8

16,101

67.0

7.6
Selling, marketing and administrative expenses
6,665

26.1

6,226

25.9

7.1
Research and development expense
3,829

15.0

3,703

15.4

3.4
Interest (income) expense, net
(23)

(0.1)

(26)

(0.1)

Other (income) expense, net*
(60)

(0.2)

273

1.1

Restructuring
145

0.5

85

0.4

Earnings before provision for taxes on income
6,762

26.5

5,840

24.3

15.8
Provision for taxes on income
1,618
...
```
[5] `JOHNSON_JOHNSON_2022Q4_EARNINGS` [21150, 22061):

```
FOURTH QUARTER
2022
2021

Johnson & Johnson and Subsidiaries

Condensed Consolidated Statement of Earnings

(Unaudited; in Millions Except Per Share Figures)
Percent
Percent
Percent
Increase
Amount
to Sales
Amount
to Sales
(Decrease)
Sales to customers
94,943
$
100.0

93,775
$
100.0

1.3
Cost of products sold
31,089

32.7

29,855

31.8

4.1
Gross Profit
63,854

67.3

63,920

68.2

(0.1)
Selling, marketing and administrative expenses
24,765

26.1

24,659

26.3

0.4
Research and development expense
14,603

15.4

14,714

15.7

(0.8)
In-process research and development
783

0.8

900

1.0

Interest (income) expense, net
(214)

(0.2)

130

0.1

Other (income) expense, net
1,871

2.0

489

0.5

Restructuring
321

0.3

252

0.3

Earnings before provision for taxes on income
21,725

22.9

22,776...
```
[6] `GENERALMILLS_2022_10K` [82074, 82190):

```
The components of our joint ventures’ net sales growth are shown in the
following table:
Fiscal 2022 vs. Fiscal 2021
```

## 12. `fixed_dense_rerank` :: `financebench_id_00464`

- **Question**: Is Boeing's business subject to cyclicality?
- **Gold Answer**: Yes, Boeing's business is subject to cyclicality due to its exposure to the airline industry which is a cyclical industry.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context.

### Gold Evidence Spans

[1] `BOEING_2022_10K` [24645, 24817):

```
Historically, the
airline industry has been cyclical and very competitive and has experienced significant profit swings and constant challenges to be more cost
competitive.
```

### Packed Context Snippets

[1] `BOEING_2018_10K` [165919, 168454):

```
GAAP) requires management to make
estimates and assumptions that affect the reported amounts of assets and liabilities and disclosure of contingent assets and liabilities at the date of
the financial statements and the reported amounts of revenues and expenses during the reporting period. Actual results could differ from those
estimates.
Operating Cycle
For classification of certain current assets and liabilities, we use the duration of the related contract or program as our operating cycle, which is
generally longer than one year .
Standards Issued and Implemented
In the first quarter of 2018, we adopted the following Accounting Standards Updates (ASUs): ASU 2014-09 , Revenue from Contracts with
Customers (Topic 606); ASU 2017-07 , Compensation - Retirement Benefits (Topic 715): Improv...
```
[2] `BOEING_2022_10K` [24138, 27118):

```
in airline passenger and cargo traffic. The principal factors underlying long-term traffic growth are
sustained economic growth and political stability both in developed and emerging markets. Demand for our commercial aircraft is further
influenced by airline profitability, availability of aircraft financing, world trade policies, government-to-government relations, technological
advances, price and other competitive factors, fuel prices, terrorism, pandemics, epidemics and environmental regulations. Historically, the
airline industry has been cyclical and very competitive and has experienced significant profit swings and constant challenges to be more cost
competitive. Significant deterioration in the global economic environment, the airline industry generally or the financial stabilit...
```
[3] `BOEING_2022_10K` [31407, 34364):

```
and implementing productivity improvements and optimizing how we manage inventory. If production rate
changes at any of our
7

Table of Contents
commercial aircraft assembly facilities are delayed or create significant disruption to our production system, or if our suppliers cannot timely
deliver components to us at the cost and rates necessary to achieve our targets, we may be unable to meet delivery schedules and/or the
financial performance of one or more of our programs may suffer.
Operational challenges impacting the production system for one or more of our commercial aircraft programs could result in additional production
delays and/or failure to meet customer demand for new aircraft, either of which would negatively impact our revenues and operating margins.
Our commercial aircra...
```
[4] `BOEING_2022_10K` [19517, 22096):

```
materials, qualification of the sources could take a year or more. During 2022,
as a result of the Russia Ukraine war, we suspended purchasing titanium from Russia. This has not disrupted our operations as we have been
able to use inventory on hand and identify alternative sources. Many major components and product equipment items are procured or
subcontracted on a sole-source basis. We continue to work with a small number of sole-source suppliers to ensure continuity of supply for
certain items.
Suppliers
We are dependent upon the ability of a large number of U.S. and non-U.S. suppliers and subcontractors to meet performance specifications,
quality standards and delivery schedules at our anticipated costs. While we maintain an extensive qualification and performance surveillance
system...
```

## 13. `fixed_hybrid_no_rerank` :: `financebench_id_00859`

- **Question**: Among all of the derivative instruments that Verizon used to manage the exposure to fluctuations of foreign currencies exchange rates or interest rates, which one had the highest notional value in FY 2021?
- **Gold Answer**: Cross currency swaps. Its notional value was $32,502 million.
- **Model Answer**: Interest rate swaps had the highest notional value at $19,779 million in FY 2021.

### Gold Evidence Spans

[1] `VERIZON_2021_10K` [381383, 382162):

```
Derivative Instruments
We enter into derivative transactions primarily to manage our exposure to fluctuations in foreign currency exchange rates and interest rates.
We employ risk management strategies, which may include the use of a variety of derivatives including interest rate swaps, cross currency
swaps, forward starting interest rate swaps, treasury rate locks, interest rate caps, swaptions and foreign exchange forwards. We do not hold
derivatives for trading purposes.
The following table sets forth the notional amounts of our outstanding derivative instruments:
(dollars in millions)
At December 31,
2021
2020
Interest rate swaps
$
19,779
$
17,768
Cross currency swaps
32,502
26,288
Forward starting interest rate swaps
1,000
2,000
Foreign exchange forwards
932
1,405
```

### Packed Context Snippets

[1] `COCACOLA_2022_10K` [301567, 304314):

```
61 million during the years ended December 31, 2022 and 2021, respectively.
Impact of Inflation and Changing Prices
Inflation affects the way we operate in many markets around the world. In general, we believe that, over time, we will be able to increase prices to counteract the majority of the
inflationary effects of increasing costs and to generate sufficient cash flows to maintain our productive capability.
ITEM 7A. QUANTITATIVE AND QUALITATIVE DISCLOSURES ABOUT MARKET RISK
Our Company uses derivative financial instruments primarily to reduce our exposure to adverse fluctuations in foreign currency exchange rates, interest rates, commodity prices
and other market risks. We do not enter into derivative financial instruments for trading purposes. As a matter of policy, all of our deriv...
```
[2] `VERIZON_2021_10K` [292045, 294831):

```
statements into U.S. dollars using average exchange rates for the period for income statement amounts and using end-of-period exchange rates
62
Verizon 2021 Annual Report on Form 10-K

for assets and liabilities. We record these translation adjustments in Accumulated other comprehensive loss, a separate component of Equity,
in our consolidated balance sheets. We record exchange gains and losses resulting from the conversion of transaction currency to functional
currency as a component of Other income (expense), net.
Employee Benefit Plans
Pension and postretirement health care and life insurance benefits earned during the year, as well as interest on projected benefit obligations,
are accrued. Prior service costs and credits resulting from changes in plan benefits are generally amortize...
```
[3] `VERIZON_2021_10K` [381057, 382969):

```
, which is a Level 2 measurement.
The fair value of our short-term and long-term debt, excluding finance leases, was as follows:
Fair Value
(dollars in millions)
Carrying
Amount
Level 1
Level 2
Level 3
Total
At December 31, 2020
$
127,778
$
103,967
$
52,785
$
— $
156,752
At December 31, 2021
149,543
106,599
62,606
—
169,205
Derivative Instruments
We enter into derivative transactions primarily to manage our exposure to fluctuations in foreign currency exchange rates and interest rates.
We employ risk management strategies, which may include the use of a variety of derivatives including interest rate swaps, cross currency
swaps, forward starting interest rate swaps, treasury rate locks, interest rate caps, swaptions and foreign exchange forwards. We do not hold
derivatives for trading pu...
```
[4] `VERIZON_2021_10K` [220017, 222761):

```
in our consolidated statement of income for the year ended
December 31, 2020. The transaction closed in February 2021.
45
Verizon 2021 Annual Report on Form 10-K

Item 7A. Quantitative and Qualitative Disclosures About Market Risk
We are exposed to various types of market risk in the normal course of business, including the impact of interest rate changes, foreign
currency exchange rate fluctuations, changes in investment, equity and commodity prices and changes in corporate tax rates. We employ risk
management strategies, which may include the use of a variety of derivatives including cross currency swaps, forward starting interest rate
swaps, interest rate swaps, interest rate caps, treasury rate locks and foreign exchange forwards. We do not hold derivatives for trading
purposes.
It ...
```

## 14. `fixed_hybrid_rerank` :: `financebench_id_00711`

- **Question**: Roughly how many times has JnJ sold its inventory in FY2022? Calculate inventory turnover ratio for FY2022; if conventional inventory management is not meaningful for the company then state that and explain why.
- **Gold Answer**: JnJ sold its inventory 2.7 times in FY2022.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided excerpts do not contain the cost of goods sold for FY2022, which is necessary to calculate the inventory turnover ratio.

### Gold Evidence Spans

[1] `JOHNSON_JOHNSON_2022_10K` [180365, 180813):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED BALANCE SHEETS
At January 1, 2023 and January 2, 2022
(Dollars in Millions Except Share and Per Share Amounts) (Note 1)
2022
2021
Assets
Current assets

Cash and cash equivalents (Notes 1 and 2)
$
14,127
14,487
Marketable securities (Notes 1 and 2)
9,392
17,121
Accounts receivable trade, less allowances for doubtful accounts $203 (2021, $230)
16,160
15,283
Inventories (Notes 1 and 3)
12,483
10,387
```
[2] `JOHNSON_JOHNSON_2022_10K` [182453, 182690):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF EARNINGS
(Dollars and Shares in Millions Except Per Share Amounts) (Note 1)
2022
2021
2020
Sales to customers
$
94,943
93,775
82,584
Cost of products sold
31,089
29,855
28,427
```

### Packed Context Snippets

[1] `JOHNSON_JOHNSON_2022_10K` [178889, 180961):

```
one or more of these matters in any reporting period may have a material adverse effect on the
Company's results of operations and cash flows for that period.
See Note 19 to the Consolidated Financial Statements included in Item 8 of this report for further information regarding legal proceedings.
Common Stock
The Company’s Common Stock is listed on the New York Stock Exchange under the symbol JNJ. As of February 10, 2023, there were 124,211 record
holders of Common Stock of the Company.
Item 7A.
QUANTITATIVE AND QUALITATIVE DISCLOSURES ABOUT MARKET RISK
The information called for by this item is incorporated herein by reference to “Item 7. Management’s Discussion and Analysis of Results of Operations
and Financial Condition - Liquidity and Capital Resources - Financing and Market Risk”...
```
[2] `ULTABEAUTY_2023_10K` [163713, 166486):

```
estimates and judgments that affect the reported amounts of our assets, liabilities, revenues, and expenses. Management
bases estimates on historical experience and other assumptions it believes to be reasonable under the circumstances and evaluates these
estimates on an on-going basis. Actual results may differ from these estimates. A discussion of our more significant estimates follows.
Management has discussed the development, selection, and disclosure of these estimates and assumptions with the Audit Committee of the
Board of Directors.
Inventory valuation
Merchandise inventories are carried at the lower of cost or net realizable value. Cost is determined using the moving average cost method
and includes costs incurred to purchase and distribute goods as well as related vendor allow...
```
[3] `CVSHEALTH_2022_10K` [466536, 469428):

```
cost of products sold on a straight-line
basis over the life of the related contract.
The Company establishes a receivable for vendor income that is earned but not yet received based on historical trends and data. The majority of vendor
receivables are collected within the following fiscal quarter. Historically, adjustments to the Company’s vendor receivables resulting from the reconciliation of
receivables recognized to the amounts collected have not been material to the Company’s operating results or financial condition.
There have not been any material changes in the way the Company accounts for vendor allowances or purchase discounts during the past three years.
Inventory
Inventories are valued at the lower of cost or net realizable value using the weighted average cost method.
The ...
```
[4] `JOHNSON_JOHNSON_2022_10K` [415094, 417269):

```
2021
$
135
—
9
144
2021 activity
(23)
—
16
(7)
Reserve balance, January 2, 2022
112
—
25
137
Current year activity:
Charges
—
15
448
463
Cash settlements
(37)
44
(3)
(439)
(432)
Settled non cash
—
(59)
(59)
Reserve balance, January 1, 2023
$
75
—
34
109
Although the restructuring program has been completed in the fiscal year 2022, the Company expects that severance charges will continue beyond that date. The reserve
balance as of January 1, 2023 is recorded in the Employee Related Obligation account in the Consolidated Balance Sheet.
Other includes project expense such as salaries for employees supporting these initiatives and consulting expenses.
Represents gain on sale of assets
(2)
(1)
(1)
(2)
(3)
102

Report of Independent Registered Public Accounting Firm
To the Board of Directors ...
```

## 15. `structure_dense_no_rerank` :: `financebench_id_03031`

- **Question**: What is Lockheed Martin's FY2021 net working capital? Define net working capital as total current assets less total current liabilities. Answer in USD millions. Respond to the question by assuming the perspective of an investment analyst who can only use the details shown within the balance sheet.
- **Gold Answer**: $5818.00
- **Model Answer**: Lockheed Martin's FY2021 net working capital, calculated as total current assets less total current liabilities, is $5,882 million.

Here's the breakdown from Chunk 4:

*   **Total current assets:** $19,815 million
*   **Total current liabilities:** $13,933 million
*   **Net working capital:** $19,815 - $13,933 = $5,882 million

### Gold Evidence Spans

[1] `LOCKHEEDMARTIN_2021_10K` [311254, 312655):

```
e of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2021
2020
Assets
Current assets
Cash and cash equivalents
$
3,604
$
3,160
Receivables, net
1,963
1,978
Contract assets
10,579
9,545
Inventories
2,981
3,545
Other current assets
688
1,150
Total current assets
19,815
19,378
Property, plant and equipment, net
7,597
7,213
Goodwill
10,813
10,806
Intangible assets, net
2,706
3,012
Deferred income taxes
2,290
3,475
Other noncurrent assets
7,652
6,826
Total assets
$
50,873
$
50,710
Liabilities and equity
Current liabilities
Accounts payable
$
780
$
880
Salaries, benefits and payroll taxes
3,108
3,163
Contract liabilities
8,107
7,545
Current maturities of long-term debt
6
500
Other current liabilities
1,996
1,845
Total current liab...
```

### Packed Context Snippets

[1] `3M_2023Q2_10Q` [276566, 277783):

```
Working capital (non-GAAP measure):
(Millions)
June 30, 2023
December 31, 2022
Change
Current assets
$
15,754
$
14,688
$
1,066
Less: Current liabilities
10,936
9,523
1,413
Working capital (non-GAAP measure)
$
4,818
$
5,165
$
(347)
Various assets and liabilities, including cash and short-term debt, can fluctuate significantly from month to month depending on short-term liquidity needs. Working capital is
not defined under U.S. generally accepted accounting principles and may not be computed the same as similarly titled measures used by other companies. The Company
defines working capital as current assets minus current liabilities. 3M believes working capital is meaningful to investors as a measure of operational efficiency and short-term
financial health.
Working capital decreased $0.3 ...
```
[2] `3M_2022_10K` [144648, 146305):

```
Working capital (non-GAAP measure):
December 31,
(Millions)
2022
2021
Change
Current assets
$
14,688 $
15,403 $
(715)
Less: Current liabilities
9,523
9,035
488
Working capital (non-GAAP measure)
$
5,165 $
6,368 $
(1,203)
Various assets and liabilities, including cash and short-term debt, can fluctuate significantly from month to month depending on short-term liquidity needs. Working capital is
not defined under U.S. generally accepted accounting principles and may not be computed the same as similarly titled measures used by other companies. The Company defines
working capital as current assets minus current liabilities. 3M believes working capital is meaningful to investors as a measure of operational efficiency and short-term financial
health.
Working capital decreased $1.2 billion co...
```
[3] `3M_2018_10K` [160576, 161968):

```
$
6,465 $
6,590 $
(125)

Various assets and liabilities, including cash and short-term debt, can fluctuate significantly from month to month depending on short-term liquidity needs.
Working capital is not defined under U.S. generally accepted accounting principles and may not be computed the same as similarly titled measures used by
other companies. The Company defines working capital as current assets minus current liabilities. 3M believes working capital is meaningful to investors
as a measure of operational efficiency and short-term financial health.

Working capital decreased $125 million compared with December 31, 2017. Current asset balance changes decreased working capital by $568 million,
driven by decreases in cash and cash equivalents and marketable securities, partially offse...
```
[4] `LOCKHEEDMARTIN_2021_10K` [311250, 312655):

```
Table of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2021
2020
Assets
Current assets
Cash and cash equivalents
$
3,604
$
3,160
Receivables, net
1,963
1,978
Contract assets
10,579
9,545
Inventories
2,981
3,545
Other current assets
688
1,150
Total current assets
19,815
19,378
Property, plant and equipment, net
7,597
7,213
Goodwill
10,813
10,806
Intangible assets, net
2,706
3,012
Deferred income taxes
2,290
3,475
Other noncurrent assets
7,652
6,826
Total assets
$
50,873
$
50,710
Liabilities and equity
Current liabilities
Accounts payable
$
780
$
880
Salaries, benefits and payroll taxes
3,108
3,163
Contract liabilities
8,107
7,545
Current maturities of long-term debt
6
500
Other current liabilities
1,996
1,845
Total current ...
```
[5] `LOCKHEEDMARTIN_2020_10K` [318822, 320231):

```
Table of Contents
Lockheed Martin Corporation
Consolidated Balance Sheets
(in millions, except par value)

December 31,
2020
2019
Assets
Current assets
Cash and cash equivalents
$
3,160
$
1,514
Receivables, net
1,978
2,337
Contract assets
9,545
9,094
Inventories
3,545
3,619
Other current assets
1,150
531
Total current assets
19,378
17,095
Property, plant and equipment, net
7,213
6,591
Goodwill
10,806
10,604
Intangible assets, net
3,012
3,213
Deferred income taxes
3,475
3,319
Other noncurrent assets
6,826
6,706
Total assets
$
50,710
$
47,528
Liabilities and equity
Current liabilities
Accounts payable
$
880
$
1,281
Contract liabilities
7,545
7,054
Salaries, benefits and payroll taxes
3,163
2,466
Current maturities of long-term debt
500
1,250
Other current liabilities
1,845
1,921
Total cur...
```

## 16. `structure_hybrid_no_rerank` :: `financebench_id_02419`

- **Question**: As of Q2'2023, is Pfizer spinning off any large business segments?
- **Gold Answer**: Yes, it's spinning off Upjohn.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context.

### Gold Evidence Spans

[1] `Pfizer_2023Q2_10Q` [146278, 146575):

```
We expect to incur costs of approximately $700 million in connection with separating Upjohn, of which approximately 90% has been incurred since inception
and through the second quarter of 2023. These charges include costs and expenses related to separation of legal entities and transaction costs.
```

### Packed Context Snippets

[1] `Pfizer_2023Q2_10Q` [145602, 148270):

```
Our Business and Strategy––Pfizer Inc. is a research-based, global biopharmaceutical company. We apply science and our global resources to bring therapies
to people that extend and significantly improve their lives. In 2023, we are making additional investments in both R&D and SI&A to support Pfizer’s near- and
longer-term growth plans, including to support anticipated new launches, commercial launch of COVID-19 products, potential pipeline programs and recently
acquired assets. We manage our commercial operations through a global structure consisting of two operating segments: Biopharma and Business Innovation.
Biopharma is the only reportable segment. See Note 13A.
We expect to incur costs of approximately $700 million in connection with separating Upjohn, of which approximately 90% h...
```
[2] `Pfizer_2023Q2_10Q` [128385, 130861):

```
Note 13. Segment, Geographic and Other Revenue Information
A. Segment Information
We manage our commercial operations through two operating segments, each led by a single manager: Biopharma and Business Innovation, an operating
segment established in the first quarter of 2023 that includes PC1, our contract development and manufacturing organization and a leading supplier of specialty
active pharmaceutical ingredients, and Pfizer Ignite, a recently launched offering that provides strategic guidance and end-to-end R&D services to select
innovative biotech companies that align with Pfizer’s R&D focus areas. Biopharma is the only reportable segment. Each operating segment has responsibility
for its commercial activities. Regional commercial organizations market, distribute and sell our pro...
```
[3] `3M_2023Q2_10Q` [207600, 210227):

```
3M’s businesses are organized, managed and internally grouped into segments based on differences in markets, products, technologies and services. 3M manages its operations
in four business segments: Safety and Industrial; Transportation and Electronics; Health Care; and Consumer. 3M’s four business segments bring together common or related
3M technologies, enhancing the development of innovative products and services and providing for efficient sharing of business resources. In July 2022, 3M announced its
intention to spin off the Health Care business as a separate public company (see Note 3 for additional information). 3M is an integrated enterprise characterized by substantial
intersegment cooperation, cost allocations and inventory transfers. Therefore, management does not represent ...
```
[4] `PFIZER_2021_10K` [17327, 18684):

```
Information relating to corporate governance at Pfizer, including our Corporate Governance Principles; Director Qualification Standards; Pfizer Policies on Business Conduct (for all of
our employees, including our Chief Executive Officer, Chief Financial Officer and Principal Accounting Officer); Code of Business Conduct and Ethics for Members of the Board of
Directors; information concerning our Directors; ways to communicate by e-mail with our Directors; information concerning our Board Committees; Committee Charters; Charter of the
Lead Independent Director; and transactions in Pfizer securities by Directors and Officers are available on our website. We will provide any of the foregoing information without charge
upon written request to our Corporate Secretary, Pfizer Inc., 235 East ...
```

## 17. `structure_dense_no_rerank` :: `financebench_id_00882`

- **Question**: As of May 26, 2023, what is the total amount Pepsico may borrow under its unsecured revolving credit agreements?
- **Gold Answer**: Total amount Pepsico may borrow under unsecured revolving credit agreements = $8,400,000,000.
- **Model Answer**: As of May 26, 2023, PepsiCo may borrow up to a total of $8,500,000,000. This is comprised of the $4,200,000,000 under the 2023 Five Year Credit Agreement and the $4,200,000,000 under the 2023 364 Day Credit Agreement. Additionally, PepsiCo may increase the commitments under either agreement to up to $4,950,000,000.

### Gold Evidence Spans

[1] `PEPSICO_2023_8K_dated-2023-05-30` [2797, 7132):

```
8.01.
Other Events.

Effective May 26, 2023, PepsiCo, Inc. (“PepsiCo”) terminated the $3,800,000,000 364 day unsecured revolving credit agreement, dated as of
May 27, 2022, among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 364 Day Credit
Agreement”). There were no outstanding borrowings under the 2022 364 Day Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 364 day unsecured revolving credit agreement (the “2023 364 Day Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 364 Day Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or...
```

### Packed Context Snippets

[1] `PEPSICO_2023_8K_dated-2023-05-30` [2792, 3216):

```
Item 8.01.
Other Events.

Effective May 26, 2023, PepsiCo, Inc. (“PepsiCo”) terminated the $3,800,000,000 364 day unsecured revolving credit agreement, dated as of
May 27, 2022, among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 364 Day Credit
Agreement”). There were no outstanding borrowings under the 2022 364 Day Credit Agreement at the time of its termination.
```
[2] `PEPSICO_2023_8K_dated-2023-05-30` [4993, 7137):

```
Effective May 26, 2023, PepsiCo terminated the $3,800,000,000 five year unsecured revolving credit agreement, dated as of May 27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,00...
```
[3] `PEPSICO_2023_8K_dated-2023-05-30` [3218, 4991):

```
On May 26, 2023, PepsiCo entered into a new $4,200,000,000 364 day unsecured revolving credit agreement (the “2023 364 Day Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 364 Day Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, subject to customary terms and conditions,
and expires on May 24, 2024. PepsiCo may also, upon the agreement of either the then existing lenders or of additional banks not currently party to the
2023 364 Day Credit Agreement, increase the commitments under the 2023 364 Day Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or
Euros. PepsiCo may request renewal of the 2023 364 Day Credit Agreement for...
```
[4] `PEPSICO_2023_8K_dated-2023-05-30` [8395, 8518):

```
EXECUTION COPY

U.S. $4,200,000,000

364-DAY
CREDIT AGREEMENT

Dated as of May 26, 2023

among

PEPSICO, INC.,
as Borrower,
```
[5] `PEPSICO_2023_8K_dated-2023-05-30` [249466, 249590):

```
EXECUTION COPY
U.S. $4,200,000,000

FIVE YEAR
CREDIT AGREEMENT

Dated as of May 26, 2023

among

PEPSICO, INC.,
as Borrower,
```
[6] `PEPSICO_2023_8K_dated-2023-05-30` [11976, 12373):

```
364-DAY CREDIT AGREEMENT

Dated as of May 26, 2023

PEPSICO, INC., a North Carolina corporation (the “Company”), the banks, financial institutions and other institutional lenders (the “Initial
Lenders”) listed on the signature pages hereof, and Citibank, N.A., as administrative agent (in such capacity, the “Agent”) for the Lenders (as hereinafter
defined), agree, as of May 26, 2023, as follows:
```
[7] `PEPSICO_2023_8K_dated-2023-05-30` [253132, 253531):

```
FIVE YEAR CREDIT AGREEMENT

Dated as of May 26, 2023

PEPSICO, INC., a North Carolina corporation (the “Company”), the banks, financial institutions and other institutional lenders (the “Initial
Lenders”) listed on the signature pages hereof, and Citibank, N.A., as administrative agent (in such capacity, the “Agent”) for the Lenders (as hereinafter
defined), agree, as of May 26, 2023, as follows:
```
[8] `PEPSICO_2022_10K` [413091, 413930):

```
99.1
364-Day Credit Agreement, dated as of May 27, 2022, among PepsiCo, as borrower, the lenders named
therein, and Citibank, N.A., as administrative agent, which is incorporated by reference to Exhibit 99.1
to PepsiCo, Inc.’s Current Report on Form 8-K filed with the Securities and Exchange Commission on
May 27, 2022.
99.2
Five-Year Credit Agreement, dated as of May 27, 2022, among PepsiCo, as borrower, the lenders
named therein, and Citibank, N.A., as administrative agent, which is incorporated by reference to
Exhibit 99.2 to PepsiCo, Inc.’s Current Report on Form 8-K filed with the Securities and Exchange
Commission on May 27, 2022.
101
The following materials from PepsiCo, Inc.’s Annual Report on Form 10-K for the fiscal year ended
December 31, 2022 formatted in iXBRL (Inline eXtens...
```
[9] `PEPSICO_2023_8K_dated-2023-05-30` [508955, 510813):

```
FORM OF REVOLVING CREDIT NOTE

U.S.$__________

Dated: __________, 20__

FOR VALUE RECEIVED, the undersigned, PEPSICO, INC., a North Carolina corporation (the “Borrower”), HEREBY PROMISES TO PAY to
the order of _____________________ (the “Lender”) for the account of its Applicable Lending Office on the Termination Date (each as defined in the
Credit Agreement referred to below) the principal amount of the Revolving Credit Advances made by the Lender to the Borrower pursuant to the Five-Year
Credit Agreement dated as of May 26, 2023 among the Borrower, the Lender and certain other lenders parties thereto, and Citibank, N.A., as Agent for the
Lender and such other lenders (as amended or modified from time to time, the “Credit Agreement”; the terms defined therein being used herein as ther...
```

## 18. `fixed_dense_no_rerank` :: `financebench_id_00517`

- **Question**: Are there any product categories / service categories that represent more than 20% of Boeing's revenue for FY2022?
- **Gold Answer**: Yes. Boeing has product and service categories that represent more than 20% of Boeing's revenue for FY2022. These categories are Commercial Airplanes which comprises 39% of total revenue, Defence which comprises 35% of total revenue and Services which comprises 26% of total revenue.
- **Model Answer**: Based on the provided context, here's the breakdown of revenue by category for FY2022 and whether any exceed 20%:

*   **Commercial Airplanes:** $25,867 million (26.4% of $66,608 million)
*   **Defense, Space & Security:** $23,162 million (26.4% of $66,608 million)
*   **Global Services:** $17,611 million (18.2% of $66,608 million)
*   **Boeing Capital:** $199 million (0.3% of $66,608 million)

Therefore, **Commercial Airplanes and Defense, Space & Security** each represent more than 20% of Boeing's revenue for FY2022.

### Gold Evidence Spans

[1] `BOEING_2022_10K` [187303, 187745):

```
The Boeing Company and Subsidiaries
Notes to the Consolidated Financial Statements
Summary of Business Segment Data
(Dollars in millions)

Years ended December 31,
2022
2021
2020
Revenues:
Commercial Airplanes
$25,867
$19,493
$16,162
Defense, Space & Security
23,162
26,540
26,257
Global Services
17,611
16,328
15,543
Boeing Capital
199
272
261
Unallocated items, eliminations and other
(231)
(347)
(65)
Total revenues
$66,608
$62,286
$58,158
```

### Packed Context Snippets

[1] `BOEING_2022_10K` [187393, 188977):

```
of Business Segment Data
(Dollars in millions)

Years ended December 31,
2022
2021
2020
Revenues:
Commercial Airplanes
$25,867
$19,493
$16,162
Defense, Space & Security
23,162
26,540
26,257
Global Services
17,611
16,328
15,543
Boeing Capital
199
272
261
Unallocated items, eliminations and other
(231)
(347)
(65)
Total revenues
$66,608
$62,286
$58,158
(Loss)/earnings from operations:
Commercial Airplanes
($2,370)
($6,475)
($13,847)
Defense, Space & Security
(3,544)
1,544
1,539
Global Services
2,727
2,017
450
Boeing Capital
29
106
63
Segment operating loss
(3,158)
(2,808)
(11,795)
Unallocated items, eliminations and other
(1,532)
(1,267)
(2,355)
FAS/CAS service cost adjustment
1,143
1,173
1,383
Loss from operations
(3,547)
(2,902)
(12,767)
Other income, net
1,058
551
447
Interest and debt ...
```
[2] `BOEING_2018_10K` [162870, 164356):

```
)
(3,556)
(3,556)
Changes in noncontrolling interests
(1)
(1)
Balance at December 31, 2017
$5,061
$6,804
($43,454)
$49,618
($16,373)
$57
$1,713
Net earnings
10,460
(21)
10,439
Other comprehensive income, net of tax of ($379)
1,290
1,290
Share-based compensation and related dividend equivalents
238
(36)
202
Treasury shares issued for stock options exercised, net
(45)
126
81
Treasury shares issued for other share-based plans, net
(229)
(20)
(249)
Common shares repurchased
(9,000)
(9,000)
Cash dividends declared ($7.19 per share)
(4,101)
(4,101)
Changes in noncontrolling interests
35
35
Balance at December 31, 2018
$5,061
$6,768
($52,348)
$55,941
($15,083)
$71
$410
See Notes to the Consolidated Financial Statements on pages 54 – 113 .
52

Table of Contents
The Boeing Company and Subsidiari...
```
[3] `BOEING_2018_10K` [164187, 166293):

```
Global Services
2,522
2,246
2,159
Boeing Capital
79
114
59
Segment operating profit
12,074
10,005
5,877
Unallocated items, eliminations and other
(1,414)
(1,099)
(707)
FAS/CAS service cost adjustment
1,327
1,438
1,357
Earnings from operations
11,987
10,344
6,527
Other income/(loss), net
92
123
(438)
Interest and debt expense
(475)
(360)
(306)
Earnings before income taxes
11,604
10,107
5,783
Income tax expense
(1,144)
(1,649)
(749)
Net earnings
$10,460
$8,458
$5,034
This information is an integral part of the Notes to the Consolidated Financial Statements. See Note 23 for further segment results.
53

Table of Contents
The Boeing Company and Subsidiaries
Notes to the Consolidated Financial Statements
Years ended December 31, 2018, 2017 and 2016
(Dollars in millions, except per share data)...
```
[4] `BOEING_2018_10K` [66484, 68435):

```
20,561
20,180
Global Services
17,018
14,581
13,819
Boeing Capital
274
307
298
Unallocated items, eliminations and other
(75)
542
(179)
Total
$101,127
$94,005
$93,496
Revenues in 2018 increased by $7,122 million or 8% compared with 2017 due to higher revenues at BCA, BDS, and BGS. BCA revenues increased
by $2,701 million due to higher 737 and 787 deliveries and favorable 737 and 787 model mix, which more than offset lower 777 and 747 deliveries .
BDS revenues increased by $2,634 million primarily due to non-US contract awards for fighters, higher weapons revenue, the final C-17 aircraft sale
and higher satellites revenue . BGS revenues increased by $2,437 million due to growth across our services portfolio, primarily driven by higher
parts revenue including the acquisition of KLX Inc. (K...
```

## 19. `fixed_dense_no_rerank` :: `financebench_id_09724`

- **Question**: What is Coca Cola's FY2021 COGS % margin? Calculate what was asked by utilizing the line items clearly shown in the income statement.
- **Gold Answer**: 39.7%
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context only includes financial data for the years 2015, 2016, 2017, and 2021. It does not contain data for FY2021 COGS % margin.

### Gold Evidence Spans

[1] `COCACOLA_2021_10K` [307121, 308339):

```
COCA-COLA COMPANY AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF INCOME
(In millions except per share data)
Year Ended December 31,
2021
2020
2019
Net Operating Revenues
$
38,655 $
33,014 $
37,266
Cost of goods sold
15,357
13,433
14,619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Col...
```

### Packed Context Snippets

[1] `COCACOLA_2017_10K` [345385, 346916):

```
of long-term debt
3,298

3,527
Accrued income taxes
410

307
Liabilities held for sale
37

710
Liabilities held for sale — discontinued operations
1,496

—
TOTAL CURRENT LIABILITIES
27,194

26,532
LONG-TERM DEBT
31,182

29,684
OTHER LIABILITIES
8,021

4,081
DEFERRED INCOME TAXES
2,522

3,753
THE COCA-COLA COMPANY SHAREOWNERS' EQUITY

Common stock, $0.25 par value; Authorized — 11,200 shares;
Issued — 7,040 and 7,040 shares, respectively
1,760

1,760
Capital surplus
15,864

14,993
Reinvested earnings
60,430

65,502
Accumulated other comprehensive income (loss)
(10,305)
(11,205)
Treasury stock, at cost — 2,781 and 2,752 shares, respectively
(50,677)
(47,988)
EQUITY ATTRIBUTABLE TO SHAREOWNERS OF THE COCA-COLA COMPANY
17,072

23,062
EQUITY ATTRIBUTABLE TO NONCONTROLLING INTERESTS
1,905

15...
```
[2] `COCACOLA_2017_10K` [633195, 634810):

```
the policies or procedures may deteriorate.
Atlanta, Georgia
February 23, 2018

148

Quarterly Data (Unaudited)
First
Quarter
Second
Quarter
Third
Quarter
Fourth
Quarter

Full Year
(In millions except per share data)

2017

Net operating revenues
$
9,118
$
9,702
$
9,078
$
7,512
$
35,410
Gross profit
5,605
6,043
5,683
4,823

22,154
Net income (loss) attributable to shareowners of
The Coca-Cola Company
1,182
1,371
1,447
(2,752)
1,248
Basic net income (loss) per share
$
0.28
$
0.32
$
0.34
$
(0.65) $
0.29
Diluted net income (loss) per share
$
0.27
$
0.32
$
0.33
$
(0.65) $
0.29
1
2016

Net operating revenues
$
10,282
$
11,539
$
10,633
$
9,409
$
41,863
Gross profit
6,213
7,068
6,502
5,615

25,398
Net income attributable to shareowners of
The Coca-Cola Company
1,483
3,448
1,046
550

6,527
Basi...
```
[3] `COCACOLA_2021_10K` [307352, 308962):

```
619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Cola Company
$
9,771 $
7,747 $
8,920
Basic Net Income Per Share
$
2.26 $
1.80 $
2.09
Diluted Net Income Per Share
$
2.25 $
1.79 $
2.07
Average Shares Outstanding — Basic
4,315
4,295
4,276
Effect of dilutive securities
25
28
38
Averag...
```
[4] `COCACOLA_2017_10K` [341081, 342734):

```
Income
73
Consolidated Balance Sheets
74
Consolidated Statements of Cash Flows
75
Consolidated Statements of Shareowners' Equity
76
Notes to Consolidated Financial Statements
77
Report of Management
145
Report of Independent Registered Public Accounting Firm
147
Report of Independent Registered Public Accounting Firm on Internal Control Over Financial Reporting
148
Quarterly Data (Unaudited)
148
71

THE COCA-COLA COMPANY AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF INCOME
Year Ended December 31,
2017

2016

2015
(In millions except per share data)

NET OPERATING REVENUES
$
35,410
$
41,863
$
44,294
Cost of goods sold
13,256

16,465

17,482
GROSS PROFIT
22,154

25,398

26,812
Selling, general and administrative expenses
12,496

15,262

16,427
Other operating charges
2,157

1,510

1,657
OPE...
```

## 20. `fixed_dense_no_rerank` :: `financebench_id_00711`

- **Question**: Roughly how many times has JnJ sold its inventory in FY2022? Calculate inventory turnover ratio for FY2022; if conventional inventory management is not meaningful for the company then state that and explain why.
- **Gold Answer**: JnJ sold its inventory 2.7 times in FY2022.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided excerpts do not contain the cost of goods sold or the ending inventory balance for FY2022, which are necessary to calculate the inventory turnover ratio.

### Gold Evidence Spans

[1] `JOHNSON_JOHNSON_2022_10K` [180365, 180813):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED BALANCE SHEETS
At January 1, 2023 and January 2, 2022
(Dollars in Millions Except Share and Per Share Amounts) (Note 1)
2022
2021
Assets
Current assets

Cash and cash equivalents (Notes 1 and 2)
$
14,127
14,487
Marketable securities (Notes 1 and 2)
9,392
17,121
Accounts receivable trade, less allowances for doubtful accounts $203 (2021, $230)
16,160
15,283
Inventories (Notes 1 and 3)
12,483
10,387
```
[2] `JOHNSON_JOHNSON_2022_10K` [182453, 182690):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF EARNINGS
(Dollars and Shares in Millions Except Per Share Amounts) (Note 1)
2022
2021
2020
Sales to customers
$
94,943
93,775
82,584
Cost of products sold
31,089
29,855
28,427
```

### Packed Context Snippets

[1] `AMD_2015_10K` [187674, 190502):

```
on product sales for estimated future price reductions and other customer
incentives in the same period that the related revenues are recorded. We base these estimates on actual historical sales returns, historical allowances, historical price reductions,
market activity and other known or anticipated trends and factors. These estimates are subject to management’s judgment and actual provisions could be different from our
estimates and current provisions, resulting in future adjustments to our revenue and operating results.
Inventory Valuation. At each balance sheet date, we evaluate our ending inventories for excess quantities and obsolescence based on projected sales outlook. This
evaluation includes analysis of historical sales levels by product and projections of future demand. Thes...
```
[2] `JOHNSON_JOHNSON_2022_10K` [178889, 180961):

```
one or more of these matters in any reporting period may have a material adverse effect on the
Company's results of operations and cash flows for that period.
See Note 19 to the Consolidated Financial Statements included in Item 8 of this report for further information regarding legal proceedings.
Common Stock
The Company’s Common Stock is listed on the New York Stock Exchange under the symbol JNJ. As of February 10, 2023, there were 124,211 record
holders of Common Stock of the Company.
Item 7A.
QUANTITATIVE AND QUALITATIVE DISCLOSURES ABOUT MARKET RISK
The information called for by this item is incorporated herein by reference to “Item 7. Management’s Discussion and Analysis of Results of Operations
and Financial Condition - Liquidity and Capital Resources - Financing and Market Risk”...
```
[3] `CVSHEALTH_2022_10K` [466536, 469428):

```
cost of products sold on a straight-line
basis over the life of the related contract.
The Company establishes a receivable for vendor income that is earned but not yet received based on historical trends and data. The majority of vendor
receivables are collected within the following fiscal quarter. Historically, adjustments to the Company’s vendor receivables resulting from the reconciliation of
receivables recognized to the amounts collected have not been material to the Company’s operating results or financial condition.
There have not been any material changes in the way the Company accounts for vendor allowances or purchase discounts during the past three years.
Inventory
Inventories are valued at the lower of cost or net realizable value using the weighted average cost method.
The ...
```
[4] `CVSHEALTH_2018_10K` [1083576, 1086535):

```
interim period between physical inventory counts. Physical
inventory counts are taken on a regular basis in each store and a continuous cycle count process is the primary procedure used to validate the inventory balances on
hand in each distribution center and mail facility to ensure that the amounts reflected in the accompanying consolidated financial statements are properly stated.
The accounting for inventory contains uncertainty since management must use judgment to estimate the inventory losses that have occurred during the interim
period between physical inventory counts. When estimating these losses, a number of factors are considered which include, but are not limited to, historical
physical inventory results on a location-by-location basis and current physical inventory loss tr...
```

## 21. `fixed_dense_no_rerank` :: `financebench_id_00705`

- **Question**: By how much did Pepsico increase its unsecured five year revolving credit agreement on May 26, 2023?
- **Gold Answer**: $400,000,000 increase.
- **Model Answer**: PepsiCo increased the commitments under the 2023 Five Year Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or Euros.

### Gold Evidence Spans

[1] `PEPSICO_2023_8K_dated-2023-05-30` [4996, 7136):

```
ective May 26, 2023, PepsiCo terminated the $3,800,000,000 five year unsecured revolving credit agreement, dated as of May 27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,0...
```

### Packed Context Snippets

[1] `PEPSICO_2023_8K_dated-2023-05-30` [5119, 7350):

```
27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,000 swing line
subfacility for Euro-denominated borrowings permitted to be borrowed on a same day basis, subject to customar...
```
[2] `PEPSICO_2023_8K_dated-2023-05-30` [3215, 5362):

```
.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 364 day unsecured revolving credit agreement (the “2023 364 Day Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 364 Day Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, subject to customary terms and conditions,
and expires on May 24, 2024. PepsiCo may also, upon the agreement of either the then existing lenders or of additional banks not currently party to the
2023 364 Day Credit Agreement, increase the commitments under the 2023 364 Day Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or
Euros. PepsiCo may request renewal of the 2023 364 Day Credit Agreement ...
```
[3] `PEPSICO_2023_8K_dated-2023-05-30` [7042, 8863):

```
, in commercial banking and/or investment banking transactions with PepsiCo and its affiliates.

The foregoing descriptions of the 2023 364 Day Credit Agreement and 2023 Five Year Credit Agreement do not purport to be complete and are
qualified in their entirety by reference to the full text of the 2023 364 Day Credit Agreement and the 2023 Five Year Credit Agreement, as applicable,
which are filed as Exhibits 99.1 and 99.2 to this Current Report on Form 8-K and incorporated by reference herein.

1

Item 9.01.
Financial Statements and Exhibits.

(d) Exhibits

99.1
364 Day Credit Agreement, dated as of May 26, 2023, among PepsiCo, as borrower, the lenders named therein, and Citibank, N.A., as
administrative agent.

99.2
Five Year Credit Agreement, dated as of May 26, 2023, among PepsiCo,...
```
[4] `PEPSICO_2022_10K` [198532, 200801):

```
.0 billion of PepsiCo
common stock which commenced on February 11, 2022 and will expire on February 28, 2026. In addition, on February 9, 2023,
we announced a 10.0% increase in our annualized dividend to $5.06 per share from $4.60 per share, effective with the dividend
expected to be paid in June 2023. We expect to return a total of approximately $7.7 billion to shareholders in 2023, comprising
dividends of approximately $6.7 billion and share repurchases of approximately $1.0 billion.
51

Table of Contents
Free Cash Flow
The table below reconciles net cash provided by operating activities, as reflected on our cash flow statement, to our free cash
flow. Free cash flow is a non-GAAP financial measure. For further information on free cash flow, see “Non-GAAP Measures.”
2022
2021
Change
Ne...
```

## 22. `fixed_dense_rerank` :: `financebench_id_09724`

- **Question**: What is Coca Cola's FY2021 COGS % margin? Calculate what was asked by utilizing the line items clearly shown in the income statement.
- **Gold Answer**: 39.7%
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided text includes Gross Profit and Selling, general and administrative expenses, but does not include Cost of Goods Sold (COGS). Therefore, it is impossible to calculate the COGS % margin.

### Gold Evidence Spans

[1] `COCACOLA_2021_10K` [307121, 308339):

```
COCA-COLA COMPANY AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF INCOME
(In millions except per share data)
Year Ended December 31,
2021
2020
2019
Net Operating Revenues
$
38,655 $
33,014 $
37,266
Cost of goods sold
15,357
13,433
14,619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Col...
```

### Packed Context Snippets

[1] `COCACOLA_2021_10K` [307352, 308962):

```
619
Gross Profit
23,298
19,581
22,647
Selling, general and administrative expenses
12,144
9,731
12,103
Other operating charges
846
853
458
Operating Income
10,308
8,997
10,086
Interest income
276
370
563
Interest expense
1,597
1,437
946
Equity income (loss) — net
1,438
978
1,049
Other income (loss) — net
2,000
841
34
Income Before Income Taxes
12,425
9,749
10,786
Income taxes
2,621
1,981
1,801
Consolidated Net Income
9,804
7,768
8,985
Less: Net income (loss) attributable to noncontrolling interests
33
21
65
Net Income Attributable to Shareowners of The Coca-Cola Company
$
9,771 $
7,747 $
8,920
Basic Net Income Per Share
$
2.26 $
1.80 $
2.09
Diluted Net Income Per Share
$
2.25 $
1.79 $
2.07
Average Shares Outstanding — Basic
4,315
4,295
4,276
Effect of dilutive securities
25
28
38
Averag...
```
[2] `COCACOLA_2017_10K` [345385, 346916):

```
of long-term debt
3,298

3,527
Accrued income taxes
410

307
Liabilities held for sale
37

710
Liabilities held for sale — discontinued operations
1,496

—
TOTAL CURRENT LIABILITIES
27,194

26,532
LONG-TERM DEBT
31,182

29,684
OTHER LIABILITIES
8,021

4,081
DEFERRED INCOME TAXES
2,522

3,753
THE COCA-COLA COMPANY SHAREOWNERS' EQUITY

Common stock, $0.25 par value; Authorized — 11,200 shares;
Issued — 7,040 and 7,040 shares, respectively
1,760

1,760
Capital surplus
15,864

14,993
Reinvested earnings
60,430

65,502
Accumulated other comprehensive income (loss)
(10,305)
(11,205)
Treasury stock, at cost — 2,781 and 2,752 shares, respectively
(50,677)
(47,988)
EQUITY ATTRIBUTABLE TO SHAREOWNERS OF THE COCA-COLA COMPANY
17,072

23,062
EQUITY ATTRIBUTABLE TO NONCONTROLLING INTERESTS
1,905

15...
```
[3] `COCACOLA_2017_10K` [342540, 344272):

```
$
6,527
$
7,351

Basic net income per share from continuing operations1
$
0.28
$
1.51
$
1.69
Basic net income per share from discontinued operations2
0.02

—

—
BASIC NET INCOME PER SHARE
$
0.29
3 $
1.51
$
1.69
Diluted net income per share from continuing operations1
$
0.27
$
1.49
$
1.67
Diluted net income per share from discontinued operations2
0.02

—

—
DILUTED NET INCOME PER SHARE
$
0.29
$
1.49
$
1.67
AVERAGE SHARES OUTSTANDING — BASIC
4,272

4,317

4,352
Effect of dilutive securities
52

50

53
AVERAGE SHARES OUTSTANDING — DILUTED
4,324

4,367

4,405
1 Calculated based on net income from continuing operations less net income from continuing operations attributable to noncontrolling
interests.
2 Calculated based on net income from discontinued operations less net income from discont...
```
[4] `COCACOLA_2022_10K` [326117, 328795):

```
Use, Value-Added and Excise Taxes
The Company collects taxes imposed directly on its customers related to sales, use, value-added, excise and other similar taxes. The Company then remits such taxes on behalf
of its customers to the applicable governmental authorities. We exclude from net operating revenues the tax amounts imposed on revenue-producing transactions that were
collected from our customers to be remitted to governmental authorities. Accordingly, such tax amounts are recorded in the line item trade accounts receivable in our
consolidated balance sheet when collection of taxes from the customer has not yet occurred and are recorded in the line item accounts payable and accrued expenses in our
consolidated balance sheet until they are remitted to the applicable governmental aut...
```

## 23. `fixed_dense_rerank` :: `financebench_id_03471`

- **Question**: By drawing conclusions from the information stated only in the statement of financial position, what is General Mills's FY2020 working capital ratio? Define working capital ratio as total current assets divided by total current liabilities. Round your answer to two decimal places.
- **Gold Answer**: 0.68
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context includes consolidated balance sheets for May 29, 2022, May 30, 2021, May 31, 2020, and May 26, 2019. It does not contain a working capital ratio for FY2020.

### Gold Evidence Spans

[1] `GENERALMILLS_2020_10K` [184003, 185484):

```
50

Consolidated Balance Sheets
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except Par Value)
May 31, 2020
May 26, 2019
ASSETS
Current assets:
Cash and cash equivalents
$
1,677.8
$
450.0
Receivables

1,615.1
1,679.7
Inventories

1,426.3
1,559.3
Prepaid expenses and other current assets

402.1
497.5
Total current assets

5,121.3
4,186.5
Land, buildings, and equipment

3,580.6
3,787.2
Goodwill

13,923.2
13,995.8
Other intangible assets

7,095.8
7,166.8
Other assets

1,085.8
974.9
Total assets
$
30,806.7
$
30,111.2
LIABILITIES AND EQUITY

Current liabilities:

Accounts payable
$
3,247.7
$
2,854.1
Current portion of long-term debt

2,331.5
1,396.5
Notes payable

279.0
1,468.7
Other current liabilities

1,633.3
1,367.8
Total current liabilities

7,491.5
7,087.1
Long-term debt

10,929....
```

### Packed Context Snippets

[1] `GENERALMILLS_2022_10K` [164249, 165629):

```
7.0
(20.7)
3.2
Reclassification to earnings:
Foreign currency translation
342.2
-
-
Hedge derivatives
35.1
13.5
4.1
Amortization of losses and prior service costs
75.8
78.9
77.9
Other comprehensive income (loss), net of tax
385.8
600.2
(308.5)
Total comprehensive income
3,120.8
2,946.2
1,902.3
Comprehensive (loss) income attributable to redeemable and
noncontrolling interests
(45.2)
121.2
10.1
Comprehensive income attributable to General Mills
$
3,166.0
$
2,825.0
$
1,892.2
See accompanying notes to consolidated financial statements.

47
Consolidated Balance Sheets
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except Par Value)
May 29, 2022
May 30, 2021
ASSETS
Current assets:
Cash and cash equivalents
$
569.4
$
1,505.2
Receivables
1,692.1
1,638.5
Inventories
1,867.3
1,820.5
Prepaid ...
```
[2] `GENERALMILLS_2020_10K` [183658, 185022):

```
(loss) income, net of tax

(308.5)
(240.6)
183.4
Total comprehensive income
1,902.3
1,545.6
2,346.4
Comprehensive income (loss) attributable to redeemable and noncontrolling interests
10.1
(10.7)
70.5
Comprehensive income attributable to General Mills
$
1,892.2
$
1,556.3
$
2,275.9
See accompanying notes to consolidated financial statements.

50

Consolidated Balance Sheets
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except Par Value)
May 31, 2020
May 26, 2019
ASSETS
Current assets:
Cash and cash equivalents
$
1,677.8
$
450.0
Receivables

1,615.1
1,679.7
Inventories

1,426.3
1,559.3
Prepaid expenses and other current assets

402.1
497.5
Total current assets

5,121.3
4,186.5
Land, buildings, and equipment

3,580.6
3,787.2
Goodwill

13,923.2
13,995.8
Other intangible assets

7,095.8...
```
[3] `GENERALMILLS_2020_10K` [184850, 186234):

```
Other liabilities

1,545.0
1,448.9
Total liabilities

21,912.6
22,191.8
Redeemable interest

544.6
551.7
Stockholders' equity:

Common stock, 754.6 shares issued, $0.10 par value

75.5
75.5
Additional paid-in capital

1,348.6
1,386.7
Retained earnings

15,982.1
14,996.7
Common stock in treasury, at cost, shares of 144.8 and 152.7

(6,433.3)
(6,779.0)
Accumulated other comprehensive loss

(2,914.4)
(2,625.4)
Total stockholders' equity

8,058.5
7,054.5
Noncontrolling interests

291.0
313.2
Total equity

8,349.5
7,367.7
Total liabilities and equity
$
30,806.7
$
30,111.2
See accompanying notes to consolidated financial statements.

51

Consolidated Statements of Total Equity and Redeemable Interest
GENERAL MILLS, INC. AND SUBSIDIARIES
(In Millions, Except per Share Data)
Fiscal Year
2020
20...
```
[4] `CORNING_2021_10K` [145017, 147145):

```
.

Refer to Note 13 (Employee Retirement Plans) to the consolidated financial statements for additional information.

Key Balance Sheet Data

Balance sheet and working capital measures are provided in the following table (in millions):

December 31,

2021

2020

Working capital
$
2,853 $
4,237
Current ratio

1.6:1
2.1:1
Trade accounts receivable, net of doubtful accounts
$
2,004 $
2,133
Days sales outstanding

49
57
Inventories
$
2,481 $
2,438
Inventory turns

3.7
3.2
Days payable outstanding (1)

50
44
Long-term debt
$
6,989 $
7,816
Total debt
$
7,044 $
7,972
Total debt to total capital

36%
37%

(1)
Includes trade payables only.

Management Assessment of Liquidity

We ended 2021 with $2.1 billion of cash and cash equivalents. Our cash and cash equivalents are held in various locations...
```

## 24. `fixed_dense_rerank` :: `financebench_id_00711`

- **Question**: Roughly how many times has JnJ sold its inventory in FY2022? Calculate inventory turnover ratio for FY2022; if conventional inventory management is not meaningful for the company then state that and explain why.
- **Gold Answer**: JnJ sold its inventory 2.7 times in FY2022.
- **Model Answer**: ABSTAIN: Insufficient information in the provided context. The provided context includes a Consolidated Balance Sheet for Johnson & Johnson as of January 1, 2023 and January 2, 2022. It lists inventories at $12,483 million (2022) and $10,387 million (2021). However, the cost of goods sold is not provided, which is necessary to calculate the inventory turnover ratio (Cost of Goods Sold / Average Inventory).

### Gold Evidence Spans

[1] `JOHNSON_JOHNSON_2022_10K` [180365, 180813):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED BALANCE SHEETS
At January 1, 2023 and January 2, 2022
(Dollars in Millions Except Share and Per Share Amounts) (Note 1)
2022
2021
Assets
Current assets

Cash and cash equivalents (Notes 1 and 2)
$
14,127
14,487
Marketable securities (Notes 1 and 2)
9,392
17,121
Accounts receivable trade, less allowances for doubtful accounts $203 (2021, $230)
16,160
15,283
Inventories (Notes 1 and 3)
12,483
10,387
```
[2] `JOHNSON_JOHNSON_2022_10K` [182453, 182690):

```
JOHNSON & JOHNSON AND SUBSIDIARIES
CONSOLIDATED STATEMENTS OF EARNINGS
(Dollars and Shares in Millions Except Per Share Amounts) (Note 1)
2022
2021
2020
Sales to customers
$
94,943
93,775
82,584
Cost of products sold
31,089
29,855
28,427
```

### Packed Context Snippets

[1] `WALMART_2019_10K` [214445, 215579):

```
—
—
—
—
—
—
(519)
(519)
Other
6
—
740
(4)
—
736
(249)
487
Balances as of January 31, 2017
3,048
305
2,371
89,354
(14,232)
77,798
2,737
80,535
Consolidated net income
—
—
—
9,862
—
9,862
661
10,523
Other comprehensive income (loss), net of
income taxes
—
—
—
—
4,051
4,051
169
4,220
Cash dividends declared ($2.04 per share)
—
—
—
(6,124)
—
(6,124)
—
(6,124)
Purchase of Company stock
(103)
(10)
(219)
(7,975)
—
(8,204)
—
(8,204)
Cash dividend declared to noncontrolling interest
—
—
—
—
—
—
(687)
(687)
Other
7
—
496
(10)
—
486
73
559
Balances as of January 31, 2018
2,952
295
2,648
85,107
(10,181)
77,869
2,953
80,822
Adoption of new accounting standards on
February 1, 2018, net of income taxes
—
—
2,361
(1,436)
925
(1)
924
Consolidated net income
—
—
—
6,670
—
6,670
509
7,179
Other comprehens...
```
[2] `JOHNSON_JOHNSON_2022_10K` [178889, 180961):

```
one or more of these matters in any reporting period may have a material adverse effect on the
Company's results of operations and cash flows for that period.
See Note 19 to the Consolidated Financial Statements included in Item 8 of this report for further information regarding legal proceedings.
Common Stock
The Company’s Common Stock is listed on the New York Stock Exchange under the symbol JNJ. As of February 10, 2023, there were 124,211 record
holders of Common Stock of the Company.
Item 7A.
QUANTITATIVE AND QUALITATIVE DISCLOSURES ABOUT MARKET RISK
The information called for by this item is incorporated herein by reference to “Item 7. Management’s Discussion and Analysis of Results of Operations
and Financial Condition - Liquidity and Capital Resources - Financing and Market Risk”...
```
[3] `JPMORGAN_2022_10K` [695101, 696372):

```
)
1,418

(76) (c)
Mortgage servicing rights

5,494 2,039
(e)

2,198
(822)

(936)
—
—
7,973
2,039
(e)
Other assets

306
194
(c)

50
(38)

(103)
2
(6)
405

191
(c)
Fair value measurements using significant unobservable inputs
Year ended
December 31, 2022
(in millions)
Fair value
at January
1, 2022
Total realized/
unrealized
(gains)/losses
Transfers
(out of)
level 3
Fair
value at
Dec. 31,
2022
Change in
unrealized
(gains)/losses
related to
financial
instruments held
at Dec. 31, 2022
Purchases
Sales
Issuances
Settlements(h)
Transfers
into
level 3
Liabilities:(a)
Deposits
$ 2,317 $ (292) (c)(f)
$
— $
— $
531 $
(114) $
— $
(280) $ 2,162
$
(76) (c)(f)
Short-term borrowings

2,481 (358) (c)(f)

—
—
3,963
(4,685)
15
(15)
1,401

90
(c)(f)
Trading liabilities – debt and equity
instruments

30
(31)...
```
[4] `CVSHEALTH_2022_10K` [466536, 469428):

```
cost of products sold on a straight-line
basis over the life of the related contract.
The Company establishes a receivable for vendor income that is earned but not yet received based on historical trends and data. The majority of vendor
receivables are collected within the following fiscal quarter. Historically, adjustments to the Company’s vendor receivables resulting from the reconciliation of
receivables recognized to the amounts collected have not been material to the Company’s operating results or financial condition.
There have not been any material changes in the way the Company accounts for vendor allowances or purchase discounts during the past three years.
Inventory
Inventories are valued at the lower of cost or net realizable value using the weighted average cost method.
The ...
```

## 25. `fixed_dense_rerank` :: `financebench_id_00705`

- **Question**: By how much did Pepsico increase its unsecured five year revolving credit agreement on May 26, 2023?
- **Gold Answer**: $400,000,000 increase.
- **Model Answer**: PepsiCo may increase the commitments under the 2023 Five Year Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or Euros.

### Gold Evidence Spans

[1] `PEPSICO_2023_8K_dated-2023-05-30` [4996, 7136):

```
ective May 26, 2023, PepsiCo terminated the $3,800,000,000 five year unsecured revolving credit agreement, dated as of May 27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,0...
```

### Packed Context Snippets

[1] `PEPSICO_2023_8K_dated-2023-05-30` [3215, 5362):

```
.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 364 day unsecured revolving credit agreement (the “2023 364 Day Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 364 Day Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, subject to customary terms and conditions,
and expires on May 24, 2024. PepsiCo may also, upon the agreement of either the then existing lenders or of additional banks not currently party to the
2023 364 Day Credit Agreement, increase the commitments under the 2023 364 Day Credit Agreement to up to $4,950,000,000 in U.S. Dollars and/or
Euros. PepsiCo may request renewal of the 2023 364 Day Credit Agreement ...
```
[2] `PEPSICO_2023_8K_dated-2023-05-30` [5119, 7350):

```
27, 2022, among
PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent (the “2022 Five Year Credit Agreement”). There were no
outstanding borrowings under the 2022 Five Year Credit Agreement at the time of its termination.

On May 26, 2023, PepsiCo entered into a new $4,200,000,000 five year unsecured revolving credit agreement (the “2023 Five Year Credit
Agreement”) among PepsiCo, as borrower, the lenders party thereto, and Citibank, N.A., as administrative agent. The 2023 Five Year Credit Agreement
enables PepsiCo and its borrowing subsidiaries to borrow up to $4,200,000,000 in U.S. Dollars and/or Euros, including a $750,000,000 swing line
subfacility for Euro-denominated borrowings permitted to be borrowed on a same day basis, subject to customar...
```
[3] `PEPSICO_2023_8K_dated-2023-05-30` [1659, 3430):

```
Nasdaq Stock Market LLC
0.875% Senior Notes due 2028

PEP28

The Nasdaq Stock Market LLC
0.500% Senior Notes due 2028

PEP28a

The Nasdaq Stock Market LLC
3.200% Senior Notes due 2029

PEP29

The Nasdaq Stock Market LLC
1.125% Senior Notes due 2031

PEP31

The Nasdaq Stock Market LLC
0.400% Senior Notes due 2032

PEP32

The Nasdaq Stock Market LLC
0.750% Senior Notes due 2033

PEP33

The Nasdaq Stock Market LLC
3.550% Senior Notes due 2034

PEP34

The Nasdaq Stock Market LLC
0.875% Senior Notes due 2039

PEP39

The Nasdaq Stock Market LLC
1.050% Senior Notes due 2050

PEP50

The Nasdaq Stock Market LLC

Indicate by check mark whether the registrant is an emerging growth company as defined in Rule 405 of the Securities Act of 1933 (§230.405 of this
chapter) or Rule 12b-2 of the Securitie...
```
[4] `PEPSICO_2023_8K_dated-2023-05-30` [7042, 8863):

```
, in commercial banking and/or investment banking transactions with PepsiCo and its affiliates.

The foregoing descriptions of the 2023 364 Day Credit Agreement and 2023 Five Year Credit Agreement do not purport to be complete and are
qualified in their entirety by reference to the full text of the 2023 364 Day Credit Agreement and the 2023 Five Year Credit Agreement, as applicable,
which are filed as Exhibits 99.1 and 99.2 to this Current Report on Form 8-K and incorporated by reference herein.

1

Item 9.01.
Financial Statements and Exhibits.

(d) Exhibits

99.1
364 Day Credit Agreement, dated as of May 26, 2023, among PepsiCo, as borrower, the lenders named therein, and Citibank, N.A., as
administrative agent.

99.2
Five Year Credit Agreement, dated as of May 26, 2023, among PepsiCo,...
```
