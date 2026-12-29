# Why each lab stops, waits or keeps spending

Written by `out/twin6/checks/why6.py` from committed outputs only: tier 1 (round 6 before the Dec 4 notes), 192 runs (2 labs x 3 policies x 2 stock rules x 16 seeds, money unlimited), and round 5, 192 runs (money limited), for contrast. Everything is simulated. Numbers are medians over 16 seeds, with the interquartile range in brackets; a range like "$6.1k-13.9k" in the statements runs over the six arms of a lab (3 policies x 2 stock rules). The automated lab is `lab=vertical, plan=parallel`; the conventional lab is `lab=conventional, plan=external`. Targets: T1 Al 0.4232, Cu 0.5559; T2 ("the higher target") Al 0.6393, Cu 0.6565.

## 1. Plain statements (for the video)

**The automated lab**

- *days 0-98.* Building. The lab pays $105k a week for the building and robots. Its campaigns spend only $875-$1.7k (aluminium) and $919-$4.0k (copper) a week of their own money. They wait on busy stations, people or crucibles (23-60% of idle days) and the WIP limit (37-71% of idle days).
- *days 98-196.* Installing. Capital still runs at $107k a week; the in-house printer arrives on day 180 and the last capital payment is on day 188. The campaigns still spend little: $1.0k-$3.0k and $185-$602 a week.
- *days 196-364.* In house. The robot cell runs around the clock from day 201. Fixed costs drop to $12k-$13k a week and the campaigns' own spending jumps to $6.1k-$14k (aluminium) and $11k-$66k (copper) a week. It reaches the higher target by day 200-362 (aluminium) and 301-399 (copper).
- *days 364-730.* Year 2: it never stops. Its best-alloy curves go flat around day 384-494 (aluminium) and 439-583 (copper), but it keeps starting new designs (9.2-10.6 a week in aluminium, 5.6-49.1 in copper) and keeps spending $3.3k-$9.5k and $16k-$59k a week. It waits only on busy stations, people or crucibles (36-71% of idle days), the WIP limit (11-25% of idle days) and people's sign-offs (8-39% of idle days), never on money.

**The conventional lab**

- *days 0-98.* No building to pay for: its fixed costs are $1.4k-$1.8k a week. Its campaigns spend $870-$1.9k (aluminium) and $313-$4.3k (copper) a week. They wait on busy stations, people or crucibles (27-60% of idle days) and the WIP limit (38-73% of idle days).
- *days 98-196.* People and partners set the pace. Spending stays low: $915-$2.9k and $228-$871 a week. Its stations wait on busy stations, people or crucibles (69-95% of idle days) and the WIP limit (5-31% of idle days).
- *days 196-364.* Still paced by people and partners: $724-$3.2k and $461-$1.4k a week. Copper's first fabrication step (partners' deposition sessions) goes without a start on 692-702 of the 730 days, almost all waiting for a free session.
- *days 364-730.* Year 2: it keeps spending because it is not finished. It reaches the higher target in only 8-16 (aluminium) and 7-12 (copper) of 16 seeds, and spends $529-$3.2k and $731-$1.1k a week. It never stops; it waits on busy stations, people or crucibles (70-92% of idle days) and the WIP limit (7-30% of idle days).

**Does either lab stop?** Neither lab stops in tier 1 (round 6 before the Dec 4 notes). No idle day at a pacing station in 192 runs is for money. The policies proposed nothing on 1 of 280,704 campaign-days. Campaigns still spend in the last 8 weeks in 381 of 384 campaign runs, and still start new designs there in 191 of 192 (automated) and 160 of 192 (conventional).

**Round 5, settled.** In round 5 the automated lab ran out of money; it had not met its aims under budget. It had spent 90% of its two campaigns' money by day 310-416 (medians of the six arms, 16 seeds each), and after that 94-100% of its idle days at the pacing stations were waits for money. With the heuristic it reached the higher aluminium target in only 7-9 of 16 seeds. The conventional lab was still spending because it spends slowly: with the heuristic and funnel it reached 90% by day 584-722 (in 14 and 9 of 16 seeds, stocked and lean); with BOFN and pKGFN it reached 90% in 0 of 64 runs and ended with $90k-$126k left (medians).

## 2. Round 5 (money limited): when the money ran out

Day each campaign had spent 90% of its budget, and the day it had less than $500 left (reference budgets $240k aluminium, $120k copper). "Money share" is the share of idle days at the pacing stations after the 90% day that were waits for money (including money held back for the partners' standing slots).

| arm | campaign | 90% spent (day) | <$500 left (day) | left at day 730 | T2 (day) | T2 before/after 90% (seeds) | money share after 90%: atomizer / fab |
|---|---|---|---|---|---|---|---|
| conventional, BOFN, lean | both | >730 (0/16) |  | $126k ($114k-$147k) |  |  |  |
|  | aluminium | >730 (0/16) | >730 (0/16) | $92k ($83k-$110k) | 383 (301-495; 15/16) | 0/0 | - / - |
|  | copper | >730 (0/16) | >730 (0/16) | $34k ($21k-$41k) | >730 (3/16) | 0/0 | - / - |
| conventional, BOFN, stocked | both | >730 (0/16) |  | $90k ($76k-$100k) |  |  |  |
|  | aluminium | >730 (1/16) | >730 (0/16) | $61k ($51k-$69k) | 241 (213-331; 15/16) | 1/0 | - / 67% |
|  | copper | >730 (0/16) | >730 (0/16) | $26k ($20k-$32k) | >730 (4/16) | 0/0 | - / - |
| conventional, heuristic/funnel, lean | both | 722 (705->730; 9/16) |  | $34k ($23k-$51k) |  |  |  |
|  | aluminium | >730 (708->730; 7/16) | >730 (0/16) | $28k ($20k-$48k) | >730 (298->730; 8/16) | 4/0 | 40% / 36% |
|  | copper | 634 (620-657; 16/16) | >730 (0/16) | $5.1k ($4.2k-$7.2k) | 548 (412->730; 11/16) | 10/1 | 0% / 0% |
| conventional, heuristic/funnel, stocked | both | 584 (562-612; 14/16) |  | $6.1k ($5.5k-$8.8k) |  |  |  |
|  | aluminium | 550 (526-592; 14/16) | >730 (653->730; 7/16) | $753 ($226-$3.0k) | >730 (332->730; 8/16) | 6/1 | 78% / 77% |
|  | copper | 655 (643-658; 16/16) | >730 (1/16) | $4.9k ($3.7k-$5.6k) | 681 (431->730; 9/16) | 8/1 | 1% / 1% |
| conventional, pKGFN, lean | both | >730 (0/16) |  | $124k ($104k-$147k) |  |  |  |
|  | aluminium | >730 (0/16) | >730 (0/16) | $92k ($74k-$107k) | 348 (286-390; 15/16) | 0/0 | - / - |
|  | copper | >730 (0/16) | >730 (0/16) | $35k ($31k-$37k) | >730 (3/16) | 0/0 | - / - |
| conventional, pKGFN, stocked | both | >730 (0/16) |  | $90k ($57k-$101k) |  |  |  |
|  | aluminium | >730 (1/16) | >730 (0/16) | $61k ($40k-$70k) | 295 (217-350; 15/16) | 1/0 | 4% / 0% |
|  | copper | >730 (0/16) | >730 (0/16) | $25k ($19k-$30k) | >730 (4/16) | 0/0 | - / - |
| automated, BOFN, lean | both | 416 (410-441; 16/16) |  | $2.9k ($1.8k-$3.7k) |  |  |  |
|  | aluminium | 431 (412-449; 16/16) | >730 (0/16) | $1.8k ($1.4k-$2.5k) | 271 (255-305; 16/16) | 16/0 | 97% / 97% |
|  | copper | 378 (361-412; 16/16) | >730 (4/16) | $765 ($551-$1.9k) | 364 (297-426; 14/16) | 11/3 | 99% / 100% |
| automated, BOFN, stocked | both | 388 (378-403; 16/16) |  | $2.5k ($1.9k-$3.4k) |  |  |  |
|  | aluminium | 400 (386-412; 16/16) | >730 (0/16) | $2.0k ($1.3k-$2.3k) | 189 (172-236; 16/16) | 16/0 | 95% / 94% |
|  | copper | 368 (334-406; 16/16) | >730 (626->730; 6/16) | $540 ($349-$1.3k) | 339 (292->730; 12/16) | 10/2 | 99% / 100% |
| automated, heuristic/funnel, lean | both | 347 (329-357; 16/16) |  | $3.0k ($2.5k-$3.5k) |  |  |  |
|  | aluminium | 350 (338-363; 16/16) | >730 (1/16) | $3.3k ($2.7k-$3.6k) | 405 (272->730; 9/16) | 6/3 | 99% / 99% |
|  | copper | 316 (291-346; 16/16) | 408 (357-457; 16/16) | $-192 ($-348-$-49) | 295 (260-370; 14/16) | 8/6 | 99% / 100% |
| automated, heuristic/funnel, stocked | both | 310 (299-335; 16/16) |  | $2.6k ($885-$3.6k) |  |  |  |
|  | aluminium | 316 (302-328; 16/16) | >730 (1/16) | $2.9k ($1.1k-$3.8k) | >730 (251->730; 7/16) | 7/0 | 98% / 99% |
|  | copper | 307 (286-322; 16/16) | 378 (363-403; 16/16) | $-0 ($-352-$41) | 323 (274-348; 15/16) | 6/9 | 99% / 100% |
| automated, pKGFN, lean | both | 403 (395-428; 16/16) |  | $3.4k ($2.3k-$3.7k) |  |  |  |
|  | aluminium | 425 (393-434; 16/16) | >730 (1/16) | $2.5k ($1.8k-$2.8k) | 272 (253-296; 16/16) | 16/0 | 99% / 98% |
|  | copper | 375 (347-416; 16/16) | >730 (713->730; 5/16) | $704 ($435-$1.5k) | 377 (303->730; 12/16) | 10/2 | 99% / 100% |
| automated, pKGFN, stocked | both | 392 (374-412; 16/16) |  | $2.6k ($1.7k-$4.1k) |  |  |  |
|  | aluminium | 390 (384-406; 16/16) | >730 (0/16) | $1.8k ($1.3k-$2.4k) | 219 (199-242; 16/16) | 16/0 | 98% / 97% |
|  | copper | 367 (343-416; 16/16) | >730 (701->730; 5/16) | $754 ($411-$1.7k) | 362 (291-495; 14/16) | 9/5 | 99% / 99% |

## 3. Tier 1 (round 6 before the Dec 4 notes): spending over time

A campaign's own money is stock, consumables, partners and services (scale-up stages are a line of their own, not included). Dollars a week by phase; total over two years; times the round-5 budget; the day it passes its round-5 budget; and the day its spending flattens (from then to day 730 it runs below 20% of its two-year pace, with at least 91 days left), with the number of seeds where it does.

| arm | campaign | $/wk days 0-98 | $/wk days 98-196 | $/wk days 196-364 | $/wk days 364-730 | two-year total | x budget | passes budget (day) | 90% of own total (day) | flattens (day) |
|---|---|---|---|---|---|---|---|---|---|---|
| conventional, BOFN, lean | aluminium | $1.0k ($959-$1.2k) | $915 ($631-$1.2k) | $724 ($543-$1.0k) | $529 ($486-$653) | $78k ($68k-$84k) | 0.3x (0.3-0.3) | >730 (0/16) | 614 (587-646; 16/16) | >730 (1/16) |
| conventional, BOFN, lean | copper | $525 ($354-$635) | $871 ($529-$1.2k) | $694 ($623-$767) | $863 ($780-$1.0k) | $92k ($84k-$97k) | 0.8x (0.7-0.8) | >730 (1/16) | 654 (634-667; 16/16) | >730 (0/16) |
| conventional, BOFN, stocked | aluminium | $1.9k ($1.7k-$2.1k) | $983 ($421-$1.2k) | $1.1k ($819-$1.2k) | $1.1k ($880-$1.2k) | $133k ($125k-$143k) | 0.6x (0.5-0.6) | >730 (0/16) | 627 (614-646; 16/16) | >730 (0/16) |
| conventional, BOFN, stocked | copper | $313 ($206-$389) | $361 ($328-$465) | $461 ($370-$760) | $786 ($542-$930) | $117k ($103k-$121k) | 1.0x (0.9-1.0) | >730 (4/16) | 614 (590-646; 16/16) | >730 (2/16) |
| conventional, heuristic/funnel, lean | aluminium | $870 ($773-$942) | $1.9k ($1.6k-$2.0k) | $2.3k ($2.1k-$2.4k) | $2.3k ($2.3k-$2.5k) | $217k ($192k-$224k) | 0.9x (0.8-0.9) | >730 (0/16) | 660 (651-669; 16/16) | >730 (0/16) |
| conventional, heuristic/funnel, lean | copper | $1.7k ($1.7k-$2.1k) | $228 ($80-$547) | $1.4k ($1.1k-$1.5k) | $1.1k ($1.0k-$1.3k) | $125k ($121k-$129k) | 1.0x (1.0-1.1) | 714 (688-724; 13/16) | 682 (642-696; 16/16) | >730 (1/16) |
| conventional, heuristic/funnel, stocked | aluminium | $1.4k ($1.2k-$1.5k) | $2.9k ($2.4k-$3.5k) | $3.2k ($3.0k-$3.4k) | $3.2k ($2.8k-$3.4k) | $316k ($301k-$328k) | 1.3x (1.2-1.4) | 570 (545-580; 16/16) | 668 (656-674; 16/16) | >730 (0/16) |
| conventional, heuristic/funnel, stocked | copper | $4.3k ($3.9k-$4.4k) | $241 ($203-$261) | $547 ($504-$653) | $1.0k ($861-$1.1k) | $150k ($147k-$159k) | 1.2x (1.2-1.3) | 536 (486-577; 16/16) | 651 (598-670; 16/16) | >730 (1/16) |
| conventional, pKGFN, lean | aluminium | $1.0k ($959-$1.2k) | $931 ($663-$1.2k) | $815 ($594-$1.0k) | $683 ($594-$753) | $84k ($79k-$90k) | 0.3x (0.3-0.4) | >730 (0/16) | 640 (614-655; 16/16) | >730 (0/16) |
| conventional, pKGFN, lean | copper | $525 ($354-$635) | $871 ($454-$1.1k) | $753 ($601-$850) | $833 ($801-$911) | $88k ($87k-$97k) | 0.7x (0.7-0.8) | >730 (1/16) | 654 (634-667; 16/16) | >730 (0/16) |
| conventional, pKGFN, stocked | aluminium | $1.9k ($1.7k-$2.1k) | $982 ($748-$1.3k) | $1.1k ($942-$1.2k) | $1.0k ($877-$1.1k) | $132k ($122k-$141k) | 0.6x (0.5-0.6) | >730 (0/16) | 630 (607-654; 16/16) | >730 (0/16) |
| conventional, pKGFN, stocked | copper | $313 ($206-$389) | $342 ($285-$402) | $526 ($351-$996) | $731 ($479-$1.0k) | $118k ($102k-$135k) | 1.0x (0.8-1.1) | >730 (613->730; 7/16) | 600 (548-641; 16/16) | >730 (1/16) |
| automated, BOFN, lean | aluminium | $985 ($897-$1.2k) | $1.0k ($874-$1.4k) | $6.1k ($4.6k-$6.7k) | $3.3k ($3.0k-$3.6k) | $341k ($310k-$372k) | 1.4x (1.3-1.6) | 502 (462-557; 16/16) | 654 (609-698; 16/16) | >730 (3/16) |
| automated, BOFN, lean | copper | $919 ($862-$1.1k) | $602 ($327-$835) | $30k ($24k-$33k) | $33k ($29k-$37k) | $2.5M ($2.3M-$2.7M) | 20.4x (19.0-22.3) | 257 (232-288; 16/16) | 684 (629-708; 16/16) | >730 (1/16) |
| automated, BOFN, stocked | aluminium | $1.7k ($1.1k-$1.8k) | $1.8k ($744-$2.9k) | $9.1k ($7.5k-$13k) | $3.4k ($2.4k-$4.8k) | $477k ($443k-$564k) | 2.0x (1.8-2.4) | 294 (275-372; 16/16) | 612 (571-666; 16/16) | >730 (628->730; 5/16) |
| automated, BOFN, stocked | copper | $2.0k ($1.9k-$2.1k) | $185 ($176-$213) | $66k ($56k-$77k) | $50k ($43k-$60k) | $4.5M ($3.9M-$4.8M) | 37.5x (32.1-40.4) | 247 (225-266; 16/16) | 638 (616-668; 16/16) | >730 (4/16) |
| automated, heuristic/funnel, lean | aluminium | $875 ($736-$978) | $1.8k ($1.3k-$2.0k) | $11k ($9.4k-$12k) | $9.5k ($8.9k-$10k) | $799k ($753k-$846k) | 3.3x (3.1-3.5) | 324 (316-350; 16/16) | 671 (662-679; 16/16) | >730 (0/16) |
| automated, heuristic/funnel, lean | copper | $1.6k ($1.6k-$2.0k) | $208 ($167-$444) | $11k ($8.1k-$13k) | $16k ($15k-$17k) | $1.1M ($1.1M-$1.2M) | 9.2x (9.0-9.7) | 260 (240-306; 16/16) | 682 (673-700; 16/16) | >730 (0/16) |
| automated, heuristic/funnel, stocked | aluminium | $1.1k ($904-$1.5k) | $3.0k ($2.4k-$3.2k) | $14k ($13k-$17k) | $9.5k ($8.7k-$10k) | $945k ($901k-$960k) | 3.9x (3.8-4.0) | 250 (235-266; 16/16) | 663 (650-685; 16/16) | >730 (0/16) |
| automated, heuristic/funnel, stocked | copper | $4.0k ($3.7k-$4.1k) | $202 ($176-$250) | $24k ($18k-$27k) | $20k ($18k-$21k) | $1.7M ($1.6M-$1.7M) | 14.1x (13.4-14.4) | 246 (231-275; 16/16) | 682 (656-695; 16/16) | >730 (0/16) |
| automated, pKGFN, lean | aluminium | $985 ($897-$1.2k) | $1.0k ($783-$1.4k) | $6.1k ($5.1k-$7.0k) | $3.7k ($3.1k-$4.1k) | $369k ($333k-$423k) | 1.5x (1.4-1.8) | 474 (444-524; 16/16) | 662 (603-675; 16/16) | >730 (2/16) |
| automated, pKGFN, lean | copper | $919 ($862-$1.1k) | $602 ($327-$835) | $27k ($20k-$32k) | $34k ($31k-$38k) | $2.3M ($2.1M-$2.7M) | 19.1x (17.6-22.8) | 258 (236-297; 16/16) | 674 (642-692; 16/16) | >730 (1/16) |
| automated, pKGFN, stocked | aluminium | $1.7k ($1.1k-$1.8k) | $1.7k ($726-$2.9k) | $8.4k ($8.0k-$9.5k) | $3.8k ($3.4k-$4.9k) | $507k ($478k-$524k) | 2.1x (2.0-2.2) | 306 (275-350; 16/16) | 634 (592-703; 16/16) | >730 (4/16) |
| automated, pKGFN, stocked | copper | $2.0k ($1.9k-$2.1k) | $185 ($172-$213) | $48k ($37k-$62k) | $59k ($49k-$76k) | $4.4M ($4.1M-$4.9M) | 36.4x (34.0-40.5) | 240 (226-280; 16/16) | 681 (624-709; 16/16) | >730 (3/16) |

The lab's fixed costs, dollars a week by phase (capital: building, robots, used equipment; running: facility and labour), and the milestones (median day).

| arm | capital + running days 0-98 | capital + running days 98-196 | capital + running days 196-364 | capital + running days 364-730 | room / in-house MIDI / last capital / robot cell / in-house MX-Lab (day) |
|---|---|---|---|---|---|
| conventional, BOFN, lean | $0 + $1.4k | $0 + $1.7k | $0 + $1.7k | $0 + $1.7k | - / - / - / - / - |
| conventional, BOFN, stocked | $0 + $1.6k | $0 + $1.9k | $0 + $2.0k | $0 + $2.0k | - / - / - / - / - |
| conventional, heuristic/funnel, lean | $0 + $1.6k | $0 + $2.0k | $0 + $2.0k | $0 + $2.1k | - / - / - / - / - |
| conventional, heuristic/funnel, stocked | $0 + $1.8k | $0 + $2.3k | $0 + $2.4k | $0 + $2.3k | - / - / - / - / - |
| conventional, pKGFN, lean | $0 + $1.4k | $0 + $1.7k | $0 + $1.8k | $0 + $1.8k | - / - / - / - / - |
| conventional, pKGFN, stocked | $0 + $1.6k | $0 + $1.9k | $0 + $2.0k | $0 + $2.0k | - / - / - / - / - |
| automated, BOFN, lean | $105k + $26k | $107k + $8.3k | $0 + $13k | $0 + $13k | 81 / 180 / 188 / 201 / 228 |
| automated, BOFN, stocked | $105k + $26k | $107k + $8.6k | $0 + $13k | $0 + $14k | 81 / 180 / 188 / 201 / 228 |
| automated, heuristic/funnel, lean | $105k + $26k | $107k + $8.7k | $0 + $12k | $0 + $12k | 81 / 180 / 188 / 201 / 228 |
| automated, heuristic/funnel, stocked | $105k + $26k | $107k + $8.9k | $0 + $13k | $0 + $13k | 81 / 180 / 188 / 201 / 228 |
| automated, pKGFN, lean | $105k + $26k | $107k + $8.3k | $0 + $13k | $0 + $13k | 81 / 180 / 188 / 201 / 228 |
| automated, pKGFN, stocked | $105k + $26k | $107k + $8.6k | $0 + $13k | $0 + $14k | 81 / 180 / 188 / 201 / 228 |

## 4. Why the pacing stations sit idle

Days in stretches of 7 or more days with no start at the station (the atomizer; the first fabrication step: printing for aluminium, small deposits for copper), each day put down to its cause from the daily log. Mean days a seed by cause; total days as a median (IQR). Money is never a cause in round 6.

| arm | campaign | station | idle days | mean days by cause |
|---|---|---|---|---|
| conventional, BOFN, lean | aluminium | atomizer | 285 (256-297) | capacity 17; WIP limit 265; policy waiting (results in flight) 4 |
| conventional, BOFN, lean | aluminium | first fabrication step | 692 (678-704) | capacity 300; WIP limit 385; decision time 1; policy waiting (results in flight) 5 |
| conventional, BOFN, lean | copper | atomizer | 470 (445-501) | capacity 469; policy waiting (results in flight) 1 |
| conventional, BOFN, lean | copper | first fabrication step | 700 (698-705) | capacity 698; policy waiting (results in flight) 1 |
| conventional, BOFN, stocked | aluminium | atomizer | 140 (118-150) | capacity 12; WIP limit 123; policy waiting (results in flight) 3 |
| conventional, BOFN, stocked | aluminium | first fabrication step | 617 (586-648) | capacity 456; WIP limit 162; decision time 1; policy waiting (results in flight) 3 |
| conventional, BOFN, stocked | copper | atomizer | 394 (355-445) | capacity 389; policy waiting (results in flight) 2 |
| conventional, BOFN, stocked | copper | first fabrication step | 696 (692-697) | capacity 692; policy waiting (results in flight) 2 |
| conventional, heuristic/funnel, lean | aluminium | atomizer | 242 (234-263) | capacity 55; WIP limit 183; decision time 1; policy waiting (results in flight) 2 |
| conventional, heuristic/funnel, lean | aluminium | first fabrication step | 380 (353-428) | capacity 191; WIP limit 213; decision time 1; policy waiting (results in flight) 2 |
| conventional, heuristic/funnel, lean | copper | atomizer | 277 (264-290) | capacity 213; WIP limit 62 |
| conventional, heuristic/funnel, lean | copper | first fabrication step | 702 (697-705) | capacity 635; WIP limit 65; policy waiting (results in flight) 1 |
| conventional, heuristic/funnel, stocked | aluminium | atomizer | 124 (99-142) | capacity 15; WIP limit 103; policy waiting (results in flight) 1 |
| conventional, heuristic/funnel, stocked | aluminium | first fabrication step | 212 (204-248) | capacity 113; WIP limit 106; policy waiting (results in flight) 1 |
| conventional, heuristic/funnel, stocked | copper | atomizer | 141 (124-157) | capacity 98; WIP limit 43 |
| conventional, heuristic/funnel, stocked | copper | first fabrication step | 692 (686-694) | capacity 645; WIP limit 45; decision time 0 |
| conventional, pKGFN, lean | aluminium | atomizer | 292 (255-314) | capacity 20; WIP limit 257; decision time 1; policy waiting (results in flight) 6 |
| conventional, pKGFN, lean | aluminium | first fabrication step | 688 (665-697) | capacity 295; WIP limit 375; decision time 2; policy waiting (results in flight) 6 |
| conventional, pKGFN, lean | copper | atomizer | 468 (454-488) | capacity 473; policy waiting (results in flight) 1 |
| conventional, pKGFN, lean | copper | first fabrication step | 698 (694-703) | capacity 696; policy waiting (results in flight) 1 |
| conventional, pKGFN, stocked | aluminium | atomizer | 109 (100-140) | capacity 12; WIP limit 105; policy waiting (results in flight) 3 |
| conventional, pKGFN, stocked | aluminium | first fabrication step | 627 (590-658) | capacity 483; WIP limit 137; decision time 1; policy waiting (results in flight) 3 |
| conventional, pKGFN, stocked | copper | atomizer | 412 (342-450) | capacity 400; policy waiting (results in flight) 2 |
| conventional, pKGFN, stocked | copper | first fabrication step | 696 (693-702) | capacity 694; policy waiting (results in flight) 2 |
| automated, BOFN, lean | aluminium | atomizer | 176 (150-200) | capacity 38; WIP limit 132; policy waiting (results in flight) 9 |
| automated, BOFN, lean | aluminium | first fabrication step | 346 (288-379) | capacity 173; WIP limit 163; policy waiting (results in flight) 9 |
| automated, BOFN, lean | copper | atomizer | 276 (244-299) | capacity 196; WIP limit 4; sign-off 74; policy waiting (results in flight) 5 |
| automated, BOFN, lean | copper | first fabrication step | 224 (214-270) | capacity 237; sign-off 8; policy waiting (results in flight) 3 |
| automated, BOFN, stocked | aluminium | atomizer | 184 (165-219) | capacity 78; WIP limit 110; policy waiting (results in flight) 3 |
| automated, BOFN, stocked | aluminium | first fabrication step | 403 (388-429) | capacity 284; WIP limit 135; policy waiting (results in flight) 3 |
| automated, BOFN, stocked | copper | atomizer | 202 (184-222) | capacity 154; sign-off 60; policy waiting (results in flight) 3 |
| automated, BOFN, stocked | copper | first fabrication step | 220 (209-266) | capacity 233; sign-off 9; policy waiting (results in flight) 2 |
| automated, heuristic/funnel, lean | aluminium | atomizer | 103 (96-113) | capacity 9; WIP limit 90; decision time 1; policy waiting (results in flight) 2 |
| automated, heuristic/funnel, lean | aluminium | first fabrication step | 162 (153-173) | capacity 72; WIP limit 91; decision time 1; policy waiting (results in flight) 2 |
| automated, heuristic/funnel, lean | copper | atomizer | 176 (158-212) | capacity 73; WIP limit 59; sign-off 55 |
| automated, heuristic/funnel, lean | copper | first fabrication step | 258 (232-307) | capacity 176; WIP limit 61; sign-off 32 |
| automated, heuristic/funnel, stocked | aluminium | atomizer | 132 (110-158) | capacity 62; WIP limit 65; policy waiting (results in flight) 2 |
| automated, heuristic/funnel, stocked | aluminium | first fabrication step | 191 (175-209) | capacity 121; WIP limit 69; decision time 0; policy waiting (results in flight) 2 |
| automated, heuristic/funnel, stocked | copper | atomizer | 194 (176-212) | capacity 92; WIP limit 48; sign-off 56 |
| automated, heuristic/funnel, stocked | copper | first fabrication step | 298 (274-332) | capacity 204; WIP limit 51; sign-off 50 |
| automated, pKGFN, lean | aluminium | atomizer | 170 (164-192) | capacity 34; WIP limit 133; policy waiting (results in flight) 9 |
| automated, pKGFN, lean | aluminium | first fabrication step | 364 (324-388) | capacity 172; WIP limit 175; policy waiting (results in flight) 9 |
| automated, pKGFN, lean | copper | atomizer | 276 (245-300) | capacity 200; WIP limit 2; sign-off 68; policy waiting (results in flight) 7 |
| automated, pKGFN, lean | copper | first fabrication step | 226 (212-270) | capacity 237; sign-off 8; policy waiting (results in flight) 4 |
| automated, pKGFN, stocked | aluminium | atomizer | 186 (149-219) | capacity 75; WIP limit 108; policy waiting (results in flight) 4 |
| automated, pKGFN, stocked | aluminium | first fabrication step | 446 (418-468) | capacity 299; WIP limit 139; policy waiting (results in flight) 4 |
| automated, pKGFN, stocked | copper | atomizer | 206 (195-227) | capacity 161; sign-off 50; policy waiting (results in flight) 4 |
| automated, pKGFN, stocked | copper | first fabrication step | 220 (204-265) | capacity 234; sign-off 9; policy waiting (results in flight) 2 |

Causes: *capacity*: a busy station, person or crucible; *WIP limit*: the WIP limit (lots already waiting to be printed or deposited); *sign-off*: a person's sign-off on a step of $2,000 or more; *decision time*: results waiting for a person's review or meeting; *policy waiting (results in flight)*: the policy waiting for results in flight; *policy waiting*: the policy waiting with nothing in flight; *not asked (before start)*: not started yet.

## 5. Does the policy ever find nothing worth doing?

Campaign-days the policy was asked and proposed nothing (all 16 seeds pooled), actions proposed a day in year 2, the share of those that started, and the policy's own counters (totals over 16 seeds). The heuristic and the funnel keep no counters.

| arm | campaign | days proposing nothing | proposed a day, year 2 | started | policy counters |
|---|---|---|---|---|---|
| conventional, BOFN, lean | aluminium | 0 of 11696 | 26 | 1.1% | calls 39871; new_calls 2607; new_low_ei 45; new_offered 16489; new_recompute 2607; prescreened 2591; recompute 2527 |
| conventional, BOFN, lean | copper | 0 of 11696 | 42 | 0.3% | calls 39744; new_calls 1418; new_offered 8693; new_recompute 1418; prescreened 1402; recompute 1410; stops 35 |
| conventional, BOFN, stocked | aluminium | 0 of 11696 | 35 | 1.4% | calls 50823; new_calls 4336; new_offered 31240; new_recompute 4336; prescreened 4320; recompute 4445 |
| conventional, BOFN, stocked | copper | 0 of 11696 | 57 | 0.3% | calls 50247; new_calls 1563; new_offered 9703; new_recompute 1563; prescreened 1547; recompute 1574; stops 58 |
| conventional, heuristic/funnel, lean | aluminium | 0 of 11696 | 29 | 2.0% | - |
| conventional, heuristic/funnel, lean | copper | 0 of 11696 | 94 | 0.2% | - |
| conventional, heuristic/funnel, stocked | aluminium | 0 of 11696 | 30 | 2.7% | - |
| conventional, heuristic/funnel, stocked | copper | 0 of 11696 | 117 | 0.1% | - |
| conventional, pKGFN, lean | aluminium | 0 of 11696 | 21 | 1.5% | calls 40506; kg_flat 894; new_calls 2969; new_offered 19868; new_recompute 2969; prescreened 2953; recompute 2825 |
| conventional, pKGFN, lean | copper | 0 of 11696 | 35 | 0.5% | calls 40308; kg_flat 607; new_calls 1515; new_offered 8947; new_recompute 1515; prescreened 1499; recompute 1411; stops 29 |
| conventional, pKGFN, stocked | aluminium | 0 of 11696 | 28 | 1.8% | calls 51417; kg_flat 2453; new_calls 4920; new_low_ei 2; new_offered 35671; new_recompute 4920; prescreened 4904; recompute 4734 |
| conventional, pKGFN, stocked | copper | 0 of 11696 | 50 | 0.3% | calls 50820; kg_flat 709; new_calls 1719; new_offered 11202; new_recompute 1719; prescreened 1703; recompute 1566; stops 57 |
| automated, BOFN, lean | aluminium | 0 of 11696 | 186 | 1.3% | calls 191022; new_calls 14465; new_offered 109160; new_recompute 14465; prescreened 14449; recompute 21891 |
| automated, BOFN, lean | copper | 0 of 11696 | 19,062 | 0.1% | calls 191928; new_calls 30240; new_offered 238876; new_recompute 30240; prescreened 30224; recompute 60850; stops 4141 |
| automated, BOFN, stocked | aluminium | 1 of 11696 | 185 | 1.3% | calls 201861; new_calls 14428; new_offered 111640; new_recompute 14428; prescreened 14412; recompute 23860 |
| automated, BOFN, stocked | copper | 0 of 11696 | 19,154 | 0.1% | calls 202467; new_calls 32518; new_low_ei 42; new_offered 255041; new_recompute 32518; prescreened 32502; recompute 63387; stops 2807 |
| automated, heuristic/funnel, lean | aluminium | 0 of 11696 | 109 | 5.4% | - |
| automated, heuristic/funnel, lean | copper | 0 of 11696 | 158 | 2.5% | - |
| automated, heuristic/funnel, stocked | aluminium | 0 of 11696 | 106 | 5.3% | - |
| automated, heuristic/funnel, stocked | copper | 0 of 11696 | 387 | 1.4% | - |
| automated, pKGFN, lean | aluminium | 0 of 11696 | 133 | 2.0% | calls 190810; kg_flat 13418; new_calls 15830; new_low_ei 8; new_offered 119599; new_recompute 15830; prescreened 15814; recompute 23674 |
| automated, pKGFN, lean | copper | 0 of 11696 | 5,879 | 0.3% | calls 191502; kg_flat 48713; new_calls 47454; new_offered 376807; new_recompute 47454; prescreened 47438; recompute 59719; stops 3078 |
| automated, pKGFN, stocked | aluminium | 0 of 11696 | 146 | 1.9% | calls 200405; kg_flat 17628; new_calls 15703; new_offered 121840; new_recompute 15703; prescreened 15687; recompute 24907 |
| automated, pKGFN, stocked | copper | 0 of 11696 | 7,341 | 0.3% | calls 201085; kg_flat 54099; new_calls 47250; new_low_ei 1; new_offered 372205; new_recompute 47250; prescreened 47234; recompute 61961; stops 3017 |

## 6. Targets, and what happens after the curve goes flat

The curve is "flat" from the first day it is within 0.01 of its two-year best. A design starts at its first booking at any station other than the HPC. Designs a week and own dollars a week are for the 26 weeks before the flat day and for the rest of the two years after it.

| arm | campaign | T1 (day) | T2 (day) | best new alloy | curve flat (day) | designs/wk before / after flat | own $/wk before / after flat | designs started | seeds starting in last 8 weeks | longest gap without a new design after day 98 (days) |
|---|---|---|---|---|---|---|---|---|---|---|
| conventional, BOFN, lean | aluminium | 520 (404-604; 14/16) | 534 (445->730; 12/16) | 0.748 (0.625-0.761) | 461 (400-567; 16/16) | 1.7 (1.5-1.8) / 1.6 (1.5-1.8) | $710 ($611-$815) / $448 ($422-$574) | 169 (163-173) | 16/16 | 42 (35-54) |
| conventional, BOFN, lean | copper | 448 (389-573; 15/16) | 560 (442->730; 10/16) | 0.671 (0.642-0.692) | 487 (424-591; 16/16) | 0.0 (0.0-0.1) / 0.1 (0.0-0.2) | $744 ($673-$888) / $943 ($721-$1.0k) | 28 (22-39) | 6/16 | 332 (235-440) |
| conventional, BOFN, stocked | aluminium | 233 (217-296; 16/16) | 270 (218-395; 16/16) | 0.772 (0.736-0.783) | 438 (297-566; 16/16) | 2.4 (2.1-2.5) / 2.3 (2.2-2.5) | $1.1k ($974-$1.3k) / $1.0k ($780-$1.2k) | 228 (222-233) | 16/16 | 51 (36-64) |
| conventional, BOFN, stocked | copper | 361 (273-480; 14/16) | 427 (302->730; 10/16) | 0.683 (0.631-0.699) | 408 (301-539; 16/16) | 0.1 (0.1-0.2) / 0.1 (0.1-0.2) | $542 ($367-$761) / $739 ($493-$792) | 22 (21-22) | 13/16 | 150 (94-224) |
| conventional, heuristic/funnel, lean | aluminium | 131 (105-192; 16/16) | >730 (592->730; 8/16) | 0.631 (0.564-0.678) | 586 (383-625; 16/16) | 1.1 (1.0-1.2) / 1.1 (1.0-1.2) | $2.1k ($2.0k-$2.4k) / $2.5k ($2.3k-$2.7k) | 112 (108-117) | 16/16 | 50 (39-60) |
| conventional, heuristic/funnel, lean | copper | 467 (385-652; 13/16) | >730 (434->730; 7/16) | 0.655 (0.617-0.680) | 516 (385-627; 16/16) | 0.4 (0.3-0.4) / 0.2 (0.2-0.3) | $1.3k ($963-$1.5k) / $1.2k ($981-$1.5k) | 36 (34-38) | 12/16 | 122 (103-156) |
| conventional, heuristic/funnel, stocked | aluminium | 112 (74-179; 16/16) | 548 (314->730; 12/16) | 0.662 (0.639-0.703) | 576 (481-639; 16/16) | 1.4 (1.3-1.6) / 1.5 (1.4-1.6) | $3.1k ($2.8k-$3.5k) / $3.2k ($3.0k-$3.4k) | 146 (139-149) | 16/16 | 34 (32-41) |
| conventional, heuristic/funnel, stocked | copper | 386 (238-503; 13/16) | 545 (312->730; 9/16) | 0.675 (0.622-0.697) | 378 (310-488; 16/16) | 0.3 (0.2-0.4) / 0.4 (0.4-0.4) | $613 ($395-$1.1k) / $926 ($789-$1.2k) | 38 (37-40) | 16/16 | 118 (72-144) |
| conventional, pKGFN, lean | aluminium | 426 (360-573; 15/16) | 566 (417->730; 10/16) | 0.722 (0.568-0.744) | 507 (444-573; 16/16) | 1.6 (1.4-1.8) / 1.6 (1.3-1.8) | $776 ($631-$1.0k) / $664 ($490-$802) | 167 (158-170) | 16/16 | 44 (40-55) |
| conventional, pKGFN, lean | copper | 447 (380-633; 13/16) | 587 (435->730; 12/16) | 0.689 (0.664-0.696) | 575 (395-691; 16/16) | 0.1 (0.0-0.2) / 0.1 (0.0-0.3) | $751 ($616-$885) / $958 ($774-$1.0k) | 28 (22-35) | 8/16 | 282 (204-420) |
| conventional, pKGFN, stocked | aluminium | 220 (186-289; 16/16) | 265 (207-373; 15/16) | 0.767 (0.743-0.792) | 499 (362-613; 16/16) | 2.3 (2.1-2.5) / 2.5 (2.3-2.6) | $1.2k ($929-$1.4k) / $877 ($728-$1.1k) | 233 (229-241) | 16/16 | 51 (35-64) |
| conventional, pKGFN, stocked | copper | 338 (272-429; 13/16) | 464 (298->730; 10/16) | 0.687 (0.625-0.701) | 377 (272-527; 16/16) | 0.1 (0.0-0.1) / 0.1 (0.1-0.2) | $478 ($384-$1.1k) / $611 ($490-$1.1k) | 22 (21-35) | 9/16 | 212 (94-363) |
| automated, BOFN, lean | aluminium | 276 (266-297; 16/16) | 276 (266-314; 16/16) | 0.816 (0.802-0.823) | 384 (330-537; 16/16) | 10.7 (5.1-12.2) / 9.7 (6.9-10.4) | $3.7k ($3.3k-$5.0k) / $3.3k ($2.9k-$3.7k) | 878 (738-947) | 16/16 | 30 (24-46) |
| automated, BOFN, lean | copper | 380 (318-421; 16/16) | 399 (342-426; 16/16) | 0.749 (0.729-0.759) | 544 (438-655; 16/16) | 33.9 (28.1-37.4) / 27.2 (22.1-28.8) | $30k ($27k-$34k) / $34k ($28k-$41k) | 2366 (2258-2498) | 16/16 | 81 (59-101) |
| automated, BOFN, stocked | aluminium | 200 (162-221; 16/16) | 200 (172-249; 16/16) | 0.817 (0.808-0.832) | 417 (310-597; 16/16) | 9.0 (6.8-10.4) / 9.5 (8.5-10.4) | $5.8k ($4.1k-$6.8k) / $3.8k ($2.0k-$5.2k) | 869 (802-968) | 16/16 | 42 (32-56) |
| automated, BOFN, stocked | copper | 310 (268-360; 16/16) | 310 (275-361; 16/16) | 0.728 (0.700-0.751) | 583 (463-632; 16/16) | 38.5 (31.0-47.0) / 35.0 (30.3-55.4) | $36k ($29k-$61k) / $61k ($45k-$74k) | 3186 (2657-3498) | 15/16 | 81 (63-116) |
| automated, heuristic/funnel, lean | aluminium | 130 (105-150; 16/16) | 362 (263-444; 16/16) | 0.697 (0.682-0.711) | 491 (315-589; 16/16) | 11.2 (5.9-11.9) / 9.2 (8.0-10.4) | $9.7k ($6.1k-$11k) / $9.0k ($8.5k-$9.6k) | 838 (778-873) | 16/16 | 28 (21-40) |
| automated, heuristic/funnel, lean | copper | 295 (273-332; 16/16) | 301 (282-348; 16/16) | 0.730 (0.720-0.741) | 439 (406-541; 16/16) | 3.8 (3.0-5.2) / 5.6 (5.4-5.8) | $15k ($13k-$15k) / $15k ($15k-$17k) | 357 (325-372) | 16/16 | 80 (67-98) |
| automated, heuristic/funnel, stocked | aluminium | 102 (84-147; 16/16) | 309 (288-369; 15/16) | 0.705 (0.687-0.736) | 494 (365-556; 16/16) | 9.8 (7.8-10.9) / 9.8 (9.2-10.8) | $10k ($9.1k-$12k) / $9.9k ($8.2k-$10k) | 811 (779-857) | 16/16 | 27 (24-34) |
| automated, heuristic/funnel, stocked | copper | 282 (260-310; 16/16) | 304 (281-333; 16/16) | 0.733 (0.723-0.747) | 448 (364-526; 16/16) | 6.0 (3.7-7.1) / 7.3 (6.9-7.6) | $22k ($17k-$25k) / $20k ($18k-$22k) | 501 (475-513) | 16/16 | 100 (74-115) |
| automated, pKGFN, lean | aluminium | 280 (244-296; 16/16) | 282 (244-308; 16/16) | 0.807 (0.795-0.817) | 453 (367-567; 16/16) | 12.1 (9.5-15.4) / 10.6 (8.1-11.9) | $4.8k ($3.7k-$5.8k) / $3.7k ($3.1k-$4.4k) | 938 (869-974) | 16/16 | 38 (31-46) |
| automated, pKGFN, lean | copper | 366 (315-409; 16/16) | 385 (338-461; 16/16) | 0.734 (0.720-0.753) | 577 (491-678; 16/16) | 33.9 (29.7-41.7) / 31.2 (27.1-37.9) | $35k ($28k-$39k) / $33k ($21k-$37k) | 2491 (2410-2712) | 16/16 | 87 (65-107) |
| automated, pKGFN, stocked | aluminium | 196 (169-225; 16/16) | 223 (190-250; 16/16) | 0.822 (0.810-0.833) | 426 (305-567; 16/16) | 10.3 (9.0-11.8) / 10.3 (9.4-11.4) | $7.0k ($5.6k-$8.4k) / $4.3k ($2.8k-$5.1k) | 922 (834-1005) | 16/16 | 46 (28-59) |
| automated, pKGFN, stocked | copper | 311 (276-334; 16/16) | 315 (283-383; 16/16) | 0.741 (0.701-0.753) | 575 (453-630; 16/16) | 37.9 (28.3-53.2) / 49.1 (38.9-63.5) | $59k ($43k-$71k) / $70k ($43k-$98k) | 3056 (2715-3221) | 16/16 | 90 (54-116) |

## 7. Stock and people's decisions

| arm | campaign | stock draws | share that waited | mean wait (days) | bought | left at day 730 |
|---|---|---|---|---|---|---|
| conventional, BOFN, lean | aluminium | 196 (190-198) | 0.99 (0.99-0.99) | 54.7 (51.9-59.6) | $52k ($50k-$61k) | $1.7k ($1.2k-$1.8k) |
| conventional, BOFN, lean | copper | 49 (41-61) | 0.97 (0.96-0.98) | 54.4 (48.2-62.6) | $58k ($54k-$65k) | $578 ($520-$638) |
| conventional, BOFN, stocked | aluminium | 260 (253-275) | 0.29 (0.23-0.34) | 26.2 (23.3-29.6) | $84k ($80k-$90k) | $18k ($17k-$21k) |
| conventional, BOFN, stocked | copper | 44 (42-48) | 0.54 (0.46-0.63) | 27.0 (21.9-29.9) | $83k ($71k-$88k) | $16k ($14k-$20k) |
| conventional, heuristic/funnel, lean | aluminium | 310 (292-315) | 0.99 (0.99-0.99) | 38.5 (37.0-41.2) | $46k ($44k-$47k) | $1.6k ($1.4k-$2.1k) |
| conventional, heuristic/funnel, lean | copper | 73 (72-75) | 0.77 (0.76-0.79) | 81.6 (75.4-88.8) | $99k ($96k-$101k) | $323 ($234-$436) |
| conventional, heuristic/funnel, stocked | aluminium | 396 (384-406) | 0.22 (0.19-0.25) | 19.8 (18.0-20.7) | $74k ($71k-$77k) | $11k ($9.9k-$12k) |
| conventional, heuristic/funnel, stocked | copper | 74 (72-75) | 0.32 (0.29-0.35) | 23.6 (21.2-25.9) | $120k ($118k-$128k) | $23k ($18k-$30k) |
| conventional, pKGFN, lean | aluminium | 198 (192-206) | 0.99 (0.99-1.00) | 52.5 (51.5-54.6) | $51k ($50k-$60k) | $1.6k ($1.4k-$1.8k) |
| conventional, pKGFN, lean | copper | 47 (43-56) | 0.98 (0.96-0.98) | 49.2 (42.3-55.8) | $59k ($56k-$63k) | $668 ($537-$837) |
| conventional, pKGFN, stocked | aluminium | 266 (259-274) | 0.24 (0.18-0.32) | 26.8 (21.5-31.6) | $86k ($82k-$94k) | $18k ($16k-$19k) |
| conventional, pKGFN, stocked | copper | 46 (41-64) | 0.61 (0.50-0.73) | 23.2 (20.1-28.4) | $82k ($71k-$97k) | $18k ($16k-$26k) |
| automated, BOFN, lean | aluminium | 1178 (1064-1311) | 1.00 (1.00-1.00) | 48.3 (47.2-50.1) | $272k ($261k-$298k) | $828 ($598-$1.2k) |
| automated, BOFN, lean | copper | 3784 (3511-3896) | 1.00 (1.00-1.00) | 35.6 (34.5-37.6) | $1.7M ($1.6M-$2.1M) | $290 ($108-$478) |
| automated, BOFN, stocked | aluminium | 1217 (1139-1395) | 0.46 (0.42-0.50) | 11.9 (10.5-14.9) | $409k ($378k-$489k) | $119k ($95k-$142k) |
| automated, BOFN, stocked | copper | 4671 (4026-5330) | 0.67 (0.59-0.72) | 11.1 (9.6-12.4) | $3.5M ($3.1M-$3.7M) | $1.1M ($864k-$1.3M) |
| automated, heuristic/funnel, lean | aluminium | 2399 (2314-2619) | 1.00 (1.00-1.00) | 37.9 (37.2-39.4) | $471k ($434k-$504k) | $792 ($422-$1.1k) |
| automated, heuristic/funnel, lean | copper | 1104 (1026-1132) | 0.68 (0.68-0.69) | 61.8 (60.7-64.0) | $942k ($907k-$987k) | $30 ($16-$82) |
| automated, heuristic/funnel, stocked | aluminium | 2316 (2209-2422) | 0.39 (0.35-0.42) | 11.8 (10.4-14.3) | $578k ($549k-$593k) | $92k ($76k-$102k) |
| automated, heuristic/funnel, stocked | copper | 1446 (1374-1464) | 0.20 (0.17-0.21) | 13.0 (12.1-15.4) | $1.4M ($1.4M-$1.5M) | $220k ($197k-$268k) |
| automated, pKGFN, lean | aluminium | 1254 (1104-1407) | 1.00 (1.00-1.00) | 49.8 (48.1-51.3) | $298k ($274k-$327k) | $1.1k ($521-$1.4k) |
| automated, pKGFN, lean | copper | 3702 (3470-4209) | 1.00 (1.00-1.00) | 32.6 (29.9-35.2) | $1.6M ($1.5M-$1.9M) | $281 ($140-$426) |
| automated, pKGFN, stocked | aluminium | 1324 (1254-1446) | 0.45 (0.40-0.48) | 12.7 (11.8-14.8) | $432k ($407k-$459k) | $107k ($88k-$126k) |
| automated, pKGFN, stocked | copper | 4784 (4212-6592) | 0.67 (0.64-0.75) | 10.9 (10.3-13.2) | $3.5M ($3.3M-$3.6M) | $979k ($653k-$1.2M) |

## 8. Things that look odd

- Bookings past the horizon: 380 campaign runs of 384 book steps that start after day 730 (1,169,714 bookings in all); the latest starts on day 77,218 (automated, pKGFN, stocked, seed 5, copper). Their cost is charged when the step is decided, inside the two years, at the partner's price for the booking date.
- automated, pKGFN, stocked, seed 5, copper: $55.0M on partners and services ($60.6M own money in all).
- automated, pKGFN, stocked, seed 15, copper: $6.9M on partners and services ($11.2M own money in all).

## 9. Checks

- `cash_daily_day730_min`: -0.23999999999068677
- `events6_sha256_ok`: 192/192
- `idle5_stretches`: 12200
- `idle6_stretches`: 10015
- `own_vs_rows_direct_max_abs`: 9.313225746154785e-10
- `row_files5`: ['out/twin5/runs/arms.jsonl.xz', 'out/twin5/runs/net.jsonl.xz', 'out/twin5/runs/net_more.jsonl.xz']
- `row_files6`: ['out/twin6/runs/arms_pre.slice-tier1-1.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-10.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-11.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-12.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-13.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-14.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-15.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-16.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-2.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-3.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-4.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-5.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-6.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-7.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-8.jsonl', 'out/twin6/runs/arms_pre.slice-tier1-9.jsonl']
- `rows5`: 192
- `rows6`: 192
- `seeds_per_group5`: 12/12 groups true
- `seeds_per_group6`: 12/12 groups true
- `target_days_match_rows`: True
- `twin_dirty_rows6`: 0
- `twin_trees6`: ['e3d828cf5b4fd49d09f06172ce20ae16321c97fb']
