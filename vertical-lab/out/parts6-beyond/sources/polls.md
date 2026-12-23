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
```
