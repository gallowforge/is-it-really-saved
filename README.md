# Is it really saved?

Of 68 "safe save" functions picked by hand, 14 reported success and left a damaged file in place of the good one when space ran short. Three of the 14 are named here: write-file-atomic, atomically and cacache. The other 11 are given only as a count, because their projects, as far as we know, have not been told.

**The chart:** [one sheet, PDF](public/is-it-really-saved.pdf). Reference chart, not peer reviewed. This is version 1.1; [what was corrected](CHANGES.md).

![14 of 68 hand-picked "safe save" functions said "saved" and left a damaged file when space ran short (Linux, tmpfs)](public/social.png)

## The result

| When space ran short, the function | Functions |
|---|---|
| said "saved" over a damaged file | 14 |
| reported the error, but the good old file was already damaged | 10 |
| said "saved", dropped the new data and kept the old file | 1 |
| kept the old file and reported the error | 43 |

By language:

| Language | Functions | "Saved" over a damaged file | Error, old file damaged | "Saved", data dropped | Old file kept, error |
|---|---|---|---|---|---|
| JavaScript (Node.js) | 11 | 6 | 0 | 0 | 5 |
| Python | 10 | 2 | 1 | 1 | 6 |
| Go | 12 | 0 | 1 | 0 | 11 |
| Rust, C and C++ | 12 | 3 | 3 | 0 | 6 |
| Java, Kotlin and .NET | 11 | 1 | 3 | 0 | 7 |
| PHP, Ruby, Perl, shell and Swift | 12 | 2 | 2 | 0 | 8 |

The rows do not rank languages: each is 10 to 12 functions picked by hand.

The functions with a name are on the sheet and in `data/named.tsv`.

**What to do:** use a named function that kept the old file. That group rests on one kind of test, a save with too little space on one file system. That is not a proof that the function is safe. Or write a new file with a call that keeps writing until every byte is written, check every error, also on closing, then rename. That is the part tested here. To survive a loss of power, also sync the file before the rename and the folder after it (see [LWN](https://lwn.net/Articles/457667/)); that was not tested. In Node.js, `fs.writeFile` and rename; in Python, an ordinary open file and `os.replace`; in Java, `Files.write` and `ATOMIC_MOVE`: all three kept the old file when space ran short. One bare `os.write` in Python did not.

**Try your own:** in bash, `(trap '' XFSZ; ulimit -f 5; your-program)` lets no file grow past 5,120 bytes. Save 8,000 bytes over a good file. Look at the file and at what the call said.

## What stands beside the number

- **Picked by hand, no plan.** The 68 were picked by hand and no plan was registered beforehand. 14 of 68 is not a rate for all libraries.
- **14 functions, 10 separate faults.** The others build on one of these. Which one builds on which was read in the source.
- **One file system.** Everything ran on tmpfs under Linux. Disks, quotas, network drives, Windows and macOS may differ.
- **Two of the 14 fail only with a larger write,** 40,000 bytes here instead of 8,000.
- **Rare or common is unknown.** Space must be short. With nothing free at all, 3 of the 14 still did it.
- **Two sets of tests, written separately,** made 11,698 runs, controls included, and put every function in the same group. The second reused some builds of the first, so they are not fully independent.
- **Killed, not crashed.** Killing the process never damaged a file of the 14, in 1,200 tries. It did for seven others. Loss of power was not tested.
- **Eight more functions** were run by one set of tests only. All kept the old file; they are not counted.

## 25 functions are not named yet

They have a finding that their project, as far as we know, has not been told. They are in every count, and `data/not-named.json` has them only as counts. For six of the 43 good ones the finding lies outside this chart: a killed process, another way of use, or space that came free during the save.

The programs that ran the tests, the line for each run and the second count name these functions, so they are not here either.

## Earlier work

That a write may store less than asked is [documented](https://man7.org/linux/man-pages/man2/write.2.html). [LWN](https://lwn.net/Articles/457667/) listed the steps of a safe save in 2011. [Pillai and others](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai) tested how applications save files when the machine crashes. [A user of atomically](https://github.com/fabiospampinato/atomically/pull/18) reported this fault. New here, as far as we found: 68 functions under the same shortage of space.

## Make the page again

```
./rebuild
```

It works out the counts from the two files in `data/` and writes `public/`, byte for byte as it is here. One count is not in these files: the 10 separate faults were read in the source and are typed in `page/words.py`. Needs Linux on x86-64 with `systemd`, Python 3.12 or later and [`uv`](https://docs.astral.sh/uv/); the first time it fetches the pinned tools of `paper-kit/`. On 29 December 2026 we cloned this copy into an empty folder, on the same machine: `./rebuild` gave every file as it is here. Not repeated that way: the runs of the functions themselves, and anything on another machine or another Linux.

## Where things are

| | |
|---|---|
| `data/named.tsv` | the functions with a name: version, condition, the file afterwards, what the call said, number of runs, and the public report if there is one. The report for write-file-atomic is the author's own |
| `data/not-named.json` | the others, as counts, and the totals over all runs |
| `data/chart.json` | every count on the page, except the 10 separate faults |
| `data/recount.tsv` | 98 values of the page beside a second count from the raw records, all the same |
| `page/`, `paper-kit/` | the page, and the kit it is drawn with |
| `CHANGES.md` | what was corrected after version 1.0 |
| `SHA256SUMS` | the hash of every file: `sha256sum -c SHA256SUMS` |

In `data/named.tsv`, `tests` is the first or the second set. The conditions: `room`, enough space; `short4096`, 4,096 bytes free; `fsize`, no file above 5,000 bytes; `fullDisk`, nothing free.

By Ali Husain, [gallowforge.dev](https://gallowforge.dev/). Code: MIT (`LICENSE-CODE.txt`). Text, data and figures: CC BY 4.0 (`LICENSE-TEXT.txt`). To cite: `CITATION.cff`.
