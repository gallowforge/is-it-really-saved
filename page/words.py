"""The words of the page. Counts come in through the braces, from data/chart.json, except FAULTS below; page/build.py fills them and counts the words.
{{key|text}} is a link of LINKS."""
TITLE = "Is it really saved?"
SLUG = "is-it-really-saved"
VERSION = "Version 1.1, corrected: see CHANGES.md in the repository"
STATE = "Reference chart, not peer reviewed"
DATE, DATE_LONG = "2026-12-29", "29 December 2026"
SUB = "Of {n} “safe save” functions picked by hand, {A} reported success and left a damaged file in place of the good one when space ran short."
ABOUT = SUB + " Another {B} reported the error, but the good old file was already gone. {D} kept the old file and said so. {named_A} of the {A} are named here, the other {held_A} are only counted."
GROUPS = {"A": ("said “saved” over a damaged file", "the good old file is gone"), "B": ("reported the error, too late", "the good old file is already damaged"),
          "C": ("said “saved” and dropped the new data", "the old file is kept"), "D": ("kept the old file, reported the error", "as a safe save should, in this test")}
HOW = "How it goes wrong, in nearly every case"
STEPS = (("8,000 bytes to save, room for 4,096", "The system stores a part of them."), ("It answers “4,096”, which is no error", "The function does not look at the number."), ("The cut file replaces the good one", "The function reports success."))
CONDITIONS = {"short4096": ("Part of it fits", "4,096 bytes free"), "fsize": ("File size limit", "at most 5,000 bytes"), "fullDisk": ("Nothing free", "0 bytes free")}
WAY = {"cacache": "put.stream"}
KEYS = (("old", "the good old file, whole"), ("cut", "a damaged file: only a part of the new content"), ("empty", "a damaged file: empty"))
READ = ("“Saved”: the call reported success. (sync): the other call ended the process, old file whole. “Damaged”: cut, empty or zeros. GLib has since merged a fix.")
LINKS = {
    "here": "https://github.com/gallowforge/is-it-really-saved",
    "write": "https://man7.org/linux/man-pages/man2/write.2.html",
    "lwn": "https://lwn.net/Articles/457667/",
    "alice": "https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai",
    "atom": "https://github.com/fabiospampinato/atomically/pull/18",
}
OWN_REPORT = "https://github.com/npm/write-file-atomic/pull/250"      # the author's own
CREDIT = ("Before this", "That a write may store less than asked is {{write|documented}}; {{lwn|LWN}} listed the steps of a safe save in 2011; {{alice|Pillai and others}} tested saving in a crash; {{atom|a user of atomically}} reported this fault. "
          "New here, as far as we found: {n} functions under the same shortage of space.")
NOTES = [
    ("What to do", "Use a named function that kept the old file: it passed one kind of test, which is no proof that it is safe. Or write a new file with a call that keeps writing until every byte is written, check every error, also on closing, then rename. "
                   "In Node.js, fs.writeFile and rename; in Python, an ordinary open file and os.replace; in Java, Files.write and ATOMIC_MOVE: all {recipes_kept} kept the old file when space ran short. One bare os.write in Python did not. To survive a loss of power, also sync the file before the rename and the folder after it ({{lwn|LWN}}); that was not tested."),
    ("Try your own", "In bash, `(trap '' XFSZ; ulimit -f 5; your-program)` lets no file grow past 5,120 bytes. Save 8,000 bytes over a good file. Look at the file and at what the call said."),
    ("Not named yet", "{held} functions have a finding that their project, as far as we know, has not been told, {held_A} of the {A} among them. All are counted. For {held_D} of the {D} it lies outside this chart: a killed process, another way of use, or space that came free during the save."),
    ("How it was measured", "A good file of 1,000 bytes was saved over with 8,000, or with 40,000 where only a larger write fails, in a sandbox with its own small file system. Two sets of tests, written separately, made {runs} runs, controls included. Both put every function in the same group. "
                            "Where the {A} fail, they fail every time: {every} of {of} runs."),
    ("What it cannot show", "The {n} were picked by hand and no plan was registered beforehand, so {A} of {n} is not a rate for all libraries, and the table does not rank languages. The {A} are {faults} separate faults; the others build on one of these. {large} of the {A} fail only with a larger write. How often it happens in real use is unknown."),
    ("One file system", "Everything ran on tmpfs under Linux. Disks, quotas, network drives, Windows and macOS may differ. The second tests reused some builds of the first."),
    ("Killed, not crashed", "Killing the process never damaged a file of the {A}, in {kills_A} tries. It did for {damaged_by_kill} others. Loss of power was not tested."),
    ("Data and code", "{{here|github.com/gallowforge/is-it-really-saved}}. {tested_once} more functions, run by one set of tests only, kept the old file; not counted."),
]
BESIDE = (0,)        # on the sheet these stand beside the table
COLUMNS = ((3, 5), (4, 1), (2, 7, 6))
FAULTS = 10          # read in the source, not counted from runs: four of the 14 call one of the other ten
LIMIT = 640
