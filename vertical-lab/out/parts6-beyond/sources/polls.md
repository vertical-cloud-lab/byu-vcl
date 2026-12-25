# Polls of threads 1 and 3 (DAL issues 636 and 638)

Each poll fetches the two sibling branches and compares each file's last commit with the copy the grid ran on, cell by cell in the columns the twin reads (thread 1: units, price, value of a month earlier; thread 3: gate, days, cost, specimens, depends_on). One foreground check each time, about every 20 minutes.

```
02:22 UTC: neither file on its branch yet (issue-636 at 32978cd, issue-638 at 95b1c6b)
03:00 UTC: both landed: part_volumes.csv at ae11b5c, test_matrix.csv at 2b3bc42 -> copied; the grid runs on these
03:08:50 UTC
part_volumes: branch head fb153a3, file last changed fb153a3 2026-12-23T03:07:44Z ; ran on ae11b5c -> CHANGED
   rows 34 -> 34 ; added 0 removed 0
   changed cells (of the columns the twin reads): 0
test_matrix: branch head 90906f9, file last changed 90906f9 2026-12-23T03:08:11Z ; ran on 2b3bc42 -> CHANGED
   rows 143 -> 143 ; added 0 removed 0
    (('I1-interbody-cage', 'I1-M05'), 'cost_high_usd', '21000', '23700')
    (('I1-interbody-cage', 'I1-M05'), 'cost_low_usd', '1900', '2200')
    (('I1-interbody-cage', 'I1-M05'), 'specimens', '16', '19')
   changed cells (of the columns the twin reads): 3
03:26:37 UTC
part_volumes: branch head 3505c48, file last changed bc1bfeb 2026-12-23T03:10:23Z ; ran on ae11b5c -> CHANGED
   rows 34 -> 34 ; added 0 removed 0
   changed cells (of the columns the twin reads): 0
test_matrix: branch head c218e20, file last changed 3f5e749 2026-12-23T03:23:24Z ; ran on 2b3bc42 -> CHANGED
   rows 143 -> 143 ; added 0 removed 0
    (('I1-interbody-cage', 'I1-M05'), 'cost_high_usd', '21000', '23700')
    (('I1-interbody-cage', 'I1-M05'), 'cost_low_usd', '1900', '2200')
    (('I1-interbody-cage', 'I1-M05'), 'specimens', '16', '19')
   changed cells (of the columns the twin reads): 3
03:43:08 UTC
part_volumes: branch head 3d6f148, file last changed 3d6f148 2026-12-23T03:31:55Z ; ran on ae11b5c -> CHANGED
   rows 34 -> 34 ; added 0 removed 0
    (('N1-debris-filter', 'total|all (total)'), 'value_per_month_earlier_usd_mid', '1200000', '1050000')
   changed cells (of the columns the twin reads): 1
test_matrix: branch head 8d013d0, file last changed f063d9b 2026-12-23T03:42:00Z ; ran on 2b3bc42 -> CHANGED
   rows 143 -> 143 ; added 0 removed 0
    (('I1-interbody-cage', 'I1-M05'), 'cost_high_usd', '21000', '23700')
    (('I1-interbody-cage', 'I1-M05'), 'cost_low_usd', '1900', '2200')
    (('I1-interbody-cage', 'I1-M05'), 'specimens', '16', '19')
   changed cells (of the columns the twin reads): 3
```

At 03:43, thread 1 lowered N1's value of a month earlier from $1.2M to $1.05M (`3d6f148`). Values are read at
report time, so the report takes thread 1's latest copy without rerunning a campaign (PR 580 did the same at
`b88bf82d`). Thread 3's later commits still change only row I1-M05: its cost (G3 dollars, $300-2,700 more) and its
specimen count, which the twin doesn't read (I1's design values rest on I1-M02, the tensile row). No gate day moves;
the campaigns keep the copy at `2b3bc42`.

```
04:02:32 UTC
part_volumes: branch head 21a14a5, file last changed 21a14a5 2026-12-23T03:49:25Z ; ran on ae11b5c -> CHANGED
   rows 34 -> 34 ; added 0 removed 0
    (('N1-debris-filter', 'total|all (total)'), 'value_per_month_earlier_usd_mid', '1200000', '1050000')
   changed cells (of the columns the twin reads): 1
test_matrix: branch head 012faa8, file last changed 012faa8 2026-12-23T04:00:13Z ; ran on 2b3bc42 -> CHANGED
   rows 143 -> 143 ; added 0 removed 0
    (('I1-interbody-cage', 'I1-M05'), 'cost_high_usd', '21000', '23700')
    (('I1-interbody-cage', 'I1-M05'), 'cost_low_usd', '1900', '2200')
    (('I1-interbody-cage', 'I1-M05'), 'specimens', '16', '19')
    (('I3-patient-specific', 'I3-T02'), 'cost_high_usd', '2400', '8000')
   changed cells (of the columns the twin reads): 4
```

At 04:02, thread 1's latest commit (`21a14a5`) still differs from the copy only in N1's value of a month. Thread 3's
latest (`012faa8`) adds one cell: the high-case cost of I3-T02, the optical 3D scan of the test plates (G4), from
$2,400 to $8,000. The first article takes the row's low case, so only I3's G4 spend can move, by at most $5,600;
no gate day moves.

```
04:22:30 UTC
part_volumes: branch head 9eb8c20, file last changed 865e79a 2026-12-23T04:10:32Z ; ran on ae11b5c -> CHANGED
   rows 34 -> 34 ; added 0 removed 0
    (('N1-debris-filter', 'total|all (total)'), 'value_per_month_earlier_usd_mid', '1200000', '1050000')
   changed cells (of the columns the twin reads): 1
test_matrix: branch head 26918c8, file last changed f0c83eb 2026-12-23T04:08:38Z ; ran on 2b3bc42 -> CHANGED
   rows 143 -> 143 ; added 0 removed 0
    (('I1-interbody-cage', 'I1-M05'), 'cost_high_usd', '21000', '23700')
    (('I1-interbody-cage', 'I1-M05'), 'cost_low_usd', '1900', '2200')
    (('I1-interbody-cage', 'I1-M05'), 'specimens', '16', '19')
    (('I3-patient-specific', 'I3-T02'), 'cost_high_usd', '2400', '8000')
   changed cells (of the columns the twin reads): 4
```

At 04:22, both files had moved again, but not in a column the twin reads: the same four cells as at 04:02.

```
05:21:33 UTC
part_volumes: branch head 9eb8c20, file last changed 865e79a 2026-12-23T04:10:32Z ; ran on ae11b5c -> CHANGED
   (the same one cell as at 04:22: N1's value of a month earlier, $1.2M -> $1.05M)
test_matrix: branch head 26918c8, file last changed f0c83eb 2026-12-23T04:08:38Z ; ran on 2b3bc42 -> CHANGED
   (the same four cells as at 04:22: I1-M05's cost and specimens, I3-T02's high-case cost)
```

The polls due at 04:42 and 05:02 were missed while the grid finished and the conventional arm was rerun. Neither
branch has moved since 04:22 (heads `9eb8c20` and `26918c8`), so nothing was lost.

```
05:41:51 UTC
part_volumes: branch head 9eb8c20, file last changed 865e79a 2026-12-23T04:10:32Z ; ran on 9eb8c20
   changed cells (of the columns the twin reads): 0      (the values now come from this copy)
test_matrix: branch head 26918c8, file last changed f0c83eb 2026-12-23T04:08:38Z ; ran on 2b3bc42 -> CHANGED
   changed cells (of the columns the twin reads): 4      (the same four as at 04:22: spend only)
```

The last poll before the final report. Neither branch has moved since 04:10.
