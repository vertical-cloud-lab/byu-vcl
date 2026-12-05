# Tier 1's bookings after day 730, and its spending to day 730

Made by `out/twin6/checks/late6.py` from tier 1's committed rows and event logs (`runs/arms_pre.jsonl.xz`, twin tree `e3d828c`, every Dec 4 switch off, the queue without an end). **Every number here is tier 1's and is superseded by tier 1b's** (the same runs with the five Dec 4 switches, among them the queue rule). Everything is simulated. Medians over 16 seeds.

Each step is paid when it is booked, at its station's fee and hourly rate drifted 3 % a year to the day the step starts, so a booking far past the two years is paid in full by day 730 at a price many times today's. Bookings are jobs at a station (the HPC stream, the scale-up stages and the helpers beside a job, the robot cell and operators, left out); the late money is their fees as charged. Tier 1's spending to day 730 is the row's two-year spending less that money: an upper bound, since each late action's own supplies ($25-$120 an action) and the stock bought for it stay in.

**The method checks out:** priced over every booking, the partners' and core facilities' fees equal the row's own `partners_services` total to the dollar in 360 of 384 campaign runs, within 2 % in 383 (the worst: 2.4 %).

## 1. Bookings after day 730, per arm

| Lab | Policy | Stock | Campaign | Bookings in all (16 seeds) | Starting after day 730 | Share | Runs with any | Median a run | Latest start, median (max) | Helpers' jobs after day 730 |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | heuristic (Al) / funnel (Cu) | stocked | aluminium | 270,278 | 4,354 | 1.6 % | 14/16 | 299 | 749 (822) | 4,354 |
| automated | heuristic (Al) / funnel (Cu) | stocked | copper | 203,017 | 1,533 | 0.8 % | 16/16 | 70 | 751 (1,549) | 1,533 |
| automated | heuristic (Al) / funnel (Cu) | lean | aluminium | 286,626 | 20,044 | 7.0 % | 16/16 | 1,251 | 917 (1,014) | 20,044 |
| automated | heuristic (Al) / funnel (Cu) | lean | copper | 151,005 | 12,825 | 8.5 % | 16/16 | 796 | 950 (1,248) | 12,825 |
| automated | BOFN | stocked | aluminium | 155,479 | 24,412 | 15.7 % | 16/16 | 776 | 826 (1,349) | 24,412 |
| automated | BOFN | stocked | copper | 627,246 | 117,084 | 18.7 % | 16/16 | 5,237 | 8,405 (21,394) | 117,084 |
| automated | BOFN | lean | aluminium | 140,248 | 15,560 | 11.1 % | 16/16 | 764 | 928 (1,137) | 15,560 |
| automated | BOFN | lean | copper | 528,233 | 50,344 | 9.5 % | 16/16 | 3,343 | 1,134 (14,079) | 50,344 |
| automated | pKGFN | stocked | aluminium | 163,683 | 27,984 | 17.1 % | 16/16 | 1,788 | 985 (1,362) | 27,984 |
| automated | pKGFN | stocked | copper | 691,796 | 213,172 | 30.8 % | 16/16 | 7,987 | 6,774 (77,219) | 213,172 |
| automated | pKGFN | lean | aluminium | 151,075 | 16,457 | 10.9 % | 16/16 | 903 | 921 (1,075) | 16,457 |
| automated | pKGFN | lean | copper | 534,627 | 69,463 | 13.0 % | 16/16 | 4,037 | 4,982 (18,608) | 69,463 |
| conventional | heuristic (Al) / funnel (Cu) | stocked | aluminium | 46,313 | 427 | 0.9 % | 16/16 | 24 | 737 (756) | 427 |
| conventional | heuristic (Al) / funnel (Cu) | stocked | copper | 9,756 | 162 | 1.7 % | 16/16 | 7 | 742 (761) | 162 |
| conventional | heuristic (Al) / funnel (Cu) | lean | aluminium | 34,574 | 1,873 | 5.4 % | 16/16 | 108 | 827 (1,079) | 1,873 |
| conventional | heuristic (Al) / funnel (Cu) | lean | copper | 9,544 | 1,148 | 12.0 % | 16/16 | 69 | 881 (1,272) | 1,148 |
| conventional | BOFN | stocked | aluminium | 30,703 | 324 | 1.1 % | 16/16 | 19 | 738 (807) | 324 |
| conventional | BOFN | stocked | copper | 8,158 | 430 | 5.3 % | 15/16 | 9 | 747 (2,963) | 430 |
| conventional | BOFN | lean | aluminium | 22,359 | 1,836 | 8.2 % | 16/16 | 100 | 831 (974) | 1,836 |
| conventional | BOFN | lean | copper | 8,000 | 1,168 | 14.6 % | 16/16 | 64 | 944 (1,914) | 1,168 |
| conventional | pKGFN | stocked | aluminium | 32,034 | 392 | 1.2 % | 16/16 | 10 | 736 (784) | 392 |
| conventional | pKGFN | stocked | copper | 8,265 | 559 | 6.8 % | 15/16 | 11 | 761 (1,900) | 559 |
| conventional | pKGFN | lean | aluminium | 23,497 | 1,902 | 8.1 % | 16/16 | 104 | 853 (990) | 1,902 |
| conventional | pKGFN | lean | copper | 8,256 | 1,404 | 17.0 % | 16/16 | 69 | 1,025 (4,146) | 1,404 |

## 2. The money: charged by day 730 for work after it, and tier 1's spending to day 730

A campaign's own money: stock, consumables, partners and services, and scale-up stages. *Booked* is the row's two-year total; *late* is what the bookings after day 730 were charged (at day-0 prices in brackets); *to day 730, fees out* is booked less the late fees. The stock is harder: an action's metal is drawn, and the reorder heuristic reorders, when the action is admitted, so the stock money also paid for late work. The last column takes out the stock money in proportion to the material draws (a lot's charge cups, a blend screen's blend) whose first booking starts after day 730, counted alike: a rough estimate.

| Lab | Policy | Stock | Campaign | Booked (row) | Late fees, as charged (day-0 prices) | Late share | To day 730, fees out | Material draws for late work (lots + blend screens, 16 seeds) | **To day 730, fees and that stock out (estimate)** | Worst run's late fees |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | heuristic (Al) / funnel (Cu) | stocked | aluminium | $1.04M | $582 ($549) | 0 % | $1.04M | 422 of 20,164 (2 % a run) | **$1.01M** | $16k |
| automated | heuristic (Al) / funnel (Cu) | stocked | copper | $1.72M | $184 ($173) | 0 % | $1.72M | 113 of 8,554 (1 % a run) | **$1.69M** | $8.0k |
| automated | heuristic (Al) / funnel (Cu) | lean | aluminium | $877k | $7.1k ($6.6k) | 1 % | $867k | 2,216 of 22,347 (8 % a run) | **$833k** | $13k |
| automated | heuristic (Al) / funnel (Cu) | lean | copper | $1.13M | $914 ($861) | 0 % | $1.13M | 1,458 of 7,263 (21 % a run) | **$968k** | $6.2k |
| automated | BOFN | stocked | aluminium | $576k | $45 ($42) | 0 % | $576k | 3,211 of 17,373 (10 % a run) | **$494k** | $5.6k |
| automated | BOFN | stocked | copper | $4.51M | $187k ($137k) | 4 % | $4.15M | 11,941 of 70,855 (10 % a run) | **$3.56M** | $809k |
| automated | BOFN | lean | aluminium | $454k | $1.3k ($1.3k) | 0 % | $452k | 1,612 of 15,321 (8 % a run) | **$411k** | $3.5k |
| automated | BOFN | lean | copper | $2.47M | $53k ($50k) | 2 % | $2.33M | 4,262 of 51,972 (9 % a run) | **$2.23M** | $294k |
| automated | pKGFN | stocked | aluminium | $565k | $64 ($60) | 0 % | $561k | 3,549 of 18,331 (20 % a run) | **$492k** | $6.5k |
| automated | pKGFN | stocked | copper | $4.41M | $165k ($146k) | 4 % | $4.16M | 26,709 of 84,758 (21 % a run) | **$3.31M** | $55.81M |
| automated | pKGFN | lean | aluminium | $450k | $1.1k ($1.0k) | 0 % | $448k | 1,643 of 16,438 (11 % a run) | **$411k** | $5.5k |
| automated | pKGFN | lean | copper | $2.32M | $84k ($77k) | 4 % | $2.22M | 4,023 of 54,864 (8 % a run) | **$2.11M** | $468k |
| conventional | heuristic (Al) / funnel (Cu) | stocked | aluminium | $333k | $2.1k ($2.0k) | 1 % | $330k | 17 of 3,495 (0 % a run) | **$330k** | $3.7k |
| conventional | heuristic (Al) / funnel (Cu) | stocked | copper | $166k | $36 ($34) | 0 % | $166k | 2 of 758 (0 % a run) | **$166k** | $1.9k |
| conventional | heuristic (Al) / funnel (Cu) | lean | aluminium | $226k | $5.8k ($5.5k) | 3 % | $216k | 182 of 2,914 (6 % a run) | **$213k** | $14k |
| conventional | heuristic (Al) / funnel (Cu) | lean | copper | $130k | $563 ($529) | 0 % | $128k | 111 of 791 (14 % a run) | **$112k** | $4.6k |
| conventional | BOFN | stocked | aluminium | $218k | $131 ($124) | 0 % | $218k | 18 of 3,663 (0 % a run) | **$218k** | $1.8k |
| conventional | BOFN | stocked | copper | $130k | $24 ($22) | 0 % | $130k | 2 of 632 (0 % a run) | **$130k** | $26k |
| conventional | BOFN | lean | aluminium | $111k | $503 ($472) | 0 % | $110k | 209 of 2,885 (7 % a run) | **$107k** | $2.0k |
| conventional | BOFN | lean | copper | $95k | $3.4k ($3.2k) | 3 % | $90k | 34 of 716 (6 % a run) | **$87k** | $15k |
| conventional | pKGFN | stocked | aluminium | $231k | $48 ($45) | 0 % | $231k | 41 of 3,782 (0 % a run) | **$231k** | $2.3k |
| conventional | pKGFN | stocked | copper | $133k | $302 ($285) | 0 % | $127k | 4 of 664 (0 % a run) | **$127k** | $13k |
| conventional | pKGFN | lean | aluminium | $132k | $913 ($856) | 1 % | $130k | 236 of 2,875 (6 % a run) | **$126k** | $2.3k |
| conventional | pKGFN | lean | copper | $95k | $4.3k ($4.0k) | 5 % | $92k | 27 of 760 (3 % a run) | **$89k** | $42k |

**The most expensive campaign run** is `r6_vertical_parallel_pkgfn3_reorder_s5`, copper: $60.66M booked, of which $55.81M was charged for 41,799 bookings that start after day 730 (the latest on day 77,219); at day-0 prices those bookings would have cost $1.41M. 5,931 of its 10,779 blend screens start after day 730. Its spending to day 730 is $4.85M with the late fees out, and about $2.75M with their stock out too.

## 3. Where the late bookings queue (all 16 seeds, the five stations with most)

| Lab | Policy | Stock | Campaign | Stations (bookings after day 730) |
|---|---|---|---|---|
| automated | heuristic (Al) / funnel (Cu) | stocked | aluminium | `robot` 3,324, `operator` 1,030, `atomizer` 970, `byu_sem@vcl` 750, `shop` 404 |
| automated | heuristic (Al) / funnel (Cu) | stocked | copper | `robot` 1,222, `atomizer` 490, `operator` 311, `byu_sem@vcl` 228, `sieve@vcl` 127 |
| automated | heuristic (Al) / funnel (Cu) | lean | aluminium | `robot` 17,005, `atomizer` 5,183, `byu_sem@vcl` 3,250, `operator` 3,039, `sieve@vcl` 1,958 |
| automated | heuristic (Al) / funnel (Cu) | lean | copper | `robot` 11,492, `atomizer` 4,457, `byu_sem@vcl` 1,631, `operator` 1,333, `shop@vcl` 1,274 |
| automated | BOFN | stocked | aluminium | `robot` 17,232, `operator` 7,180, `atomizer` 6,751, `byu_sem@vcl` 3,624, `shop` 3,237 |
| automated | BOFN | stocked | copper | `robot` 75,309, `operator` 41,775, `byu_sem@vcl` 19,666, `atomizer` 11,419, `utah_mxlab@vcl` 11,278 |
| automated | BOFN | lean | aluminium | `robot` 13,159, `atomizer` 4,659, `byu_sem@vcl` 2,498, `operator` 2,401, `sieve@vcl` 1,743 |
| automated | BOFN | lean | copper | `robot` 41,251, `operator` 9,093, `atomizer` 8,740, `byu_sem@vcl` 8,334, `utah_mxlab@vcl` 4,276 |
| automated | pKGFN | stocked | aluminium | `robot` 19,728, `operator` 8,256, `atomizer` 7,475, `byu_sem@vcl` 4,269, `shop` 3,579 |
| automated | pKGFN | stocked | copper | `robot` 133,462, `operator` 79,710, `byu_sem@vcl` 36,720, `utah_mxlab@vcl` 25,033, `doser` 24,868 |
| automated | pKGFN | lean | aluminium | `robot` 13,799, `atomizer` 4,981, `byu_sem@vcl` 2,658, `operator` 2,658, `sieve@vcl` 1,898 |
| automated | pKGFN | lean | copper | `robot` 49,559, `operator` 19,904, `byu_sem@vcl` 10,618, `atomizer` 8,098, `prep` 6,140 |
| conventional | heuristic (Al) / funnel (Cu) | stocked | aluminium | `operator` 427, `atomizer` 104, `byu_sem` 89, `sieve` 56, `psd` 56 |
| conventional | heuristic (Al) / funnel (Cu) | stocked | copper | `operator` 162, `atomizer` 52, `byu_sem` 26, `sieve` 21, `psd` 21 |
| conventional | heuristic (Al) / funnel (Cu) | lean | aluminium | `operator` 1,873, `atomizer` 433, `byu_sem` 326, `sieve` 222, `psd` 222 |
| conventional | heuristic (Al) / funnel (Cu) | lean | copper | `operator` 1,148, `atomizer` 406, `byu_sem` 156, `sieve` 141, `psd` 141 |
| conventional | BOFN | stocked | aluminium | `operator` 324, `atomizer` 99, `byu_sem` 62, `sieve` 53, `psd` 53 |
| conventional | BOFN | stocked | copper | `operator` 430, `byu_sem` 90, `hardness` 80, `prep` 75, `utah_mxlab` 73 |
| conventional | BOFN | lean | aluminium | `operator` 1,836, `atomizer` 551, `byu_sem` 288, `sieve` 279, `psd` 279 |
| conventional | BOFN | lean | copper | `operator` 1,168, `byu_sem` 218, `atomizer` 216, `hardness` 182, `prep` 177 |
| conventional | pKGFN | stocked | aluminium | `operator` 392, `atomizer` 113, `byu_sem` 65, `sieve` 61, `psd` 61 |
| conventional | pKGFN | stocked | copper | `operator` 559, `byu_sem` 122, `hardness` 114, `prep` 111, `utah_mxlab` 110 |
| conventional | pKGFN | lean | aluminium | `operator` 1,902, `atomizer` 548, `byu_sem` 290, `sieve` 278, `psd` 278 |
| conventional | pKGFN | lean | copper | `operator` 1,404, `byu_sem` 285, `hardness` 251, `prep` 249, `utah_mxlab` 243 |

## 4. Tier 1's spending to day 730 by category (medians)

| Lab | Policy | Stock | Campaign | Stock | Consumables | Partners and services | Stages | All |
|---|---|---|---|---|---|---|---|---|
| automated | heuristic (Al) / funnel (Cu) | stocked | aluminium | $578k | $307k | $52k | $84k | $1.04M |
| automated | heuristic (Al) / funnel (Cu) | stocked | copper | $1.45M | $236k | $7.6k | $35k | $1.72M |
| automated | heuristic (Al) / funnel (Cu) | lean | aluminium | $471k | $301k | $20k | $62k | $867k |
| automated | heuristic (Al) / funnel (Cu) | lean | copper | $942k | $162k | $5.3k | $35k | $1.13M |
| automated | BOFN | stocked | aluminium | $409k | $61k | $7.5k | $77k | $576k |
| automated | BOFN | stocked | copper | $3.46M | $636k | $9.3k | $28k | $4.15M |
| automated | BOFN | lean | aluminium | $272k | $59k | $2.4k | $107k | $452k |
| automated | BOFN | lean | copper | $1.72M | $580k | $7.7k | $28k | $2.33M |
| automated | pKGFN | stocked | aluminium | $432k | $50k | $8.4k | $65k | $561k |
| automated | pKGFN | stocked | copper | $3.54M | $611k | $9.1k | $28k | $4.16M |
| automated | pKGFN | lean | aluminium | $298k | $58k | $2.4k | $79k | $448k |
| automated | pKGFN | lean | copper | $1.64M | $566k | $7.7k | $28k | $2.22M |
| conventional | heuristic (Al) / funnel (Cu) | stocked | aluminium | $74k | $20k | $222k | $12k | $330k |
| conventional | heuristic (Al) / funnel (Cu) | stocked | copper | $120k | $1.9k | $26k | $7.0k | $166k |
| conventional | heuristic (Al) / funnel (Cu) | lean | aluminium | $46k | $14k | $148k | $9.4k | $216k |
| conventional | heuristic (Al) / funnel (Cu) | lean | copper | $99k | $1.5k | $22k | $0 | $128k |
| conventional | BOFN | stocked | aluminium | $84k | $2.7k | $42k | $88k | $218k |
| conventional | BOFN | stocked | copper | $83k | $2.4k | $29k | $28k | $130k |
| conventional | BOFN | lean | aluminium | $52k | $1.1k | $20k | $28k | $110k |
| conventional | BOFN | lean | copper | $58k | $2.1k | $26k | $3.0k | $90k |
| conventional | pKGFN | stocked | aluminium | $86k | $3.2k | $40k | $97k | $231k |
| conventional | pKGFN | stocked | copper | $82k | $2.6k | $29k | $21k | $127k |
| conventional | pKGFN | lean | aluminium | $51k | $1.8k | $27k | $38k | $130k |
| conventional | pKGFN | lean | copper | $59k | $2.1k | $25k | $6.0k | $92k |
