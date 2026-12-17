# Changes to this run directory after the run

The run wrote every file in this directory. One of them was changed before it was committed, and
this note was added. Nothing else differs from what the run wrote.

**`config.snapshot.yaml`, two lines.**

| Line | Key | As the run wrote it | As committed |
|-----:|-----|---------------------|--------------|
| 68 | `llm.cache_dir` | an absolute path to the cache on the machine the run ran on | `cache` |
| 119 | `run.out_dir` | an absolute path to the run folder on that machine | `runs` |

**Why.** The repository is public, and both paths named a personal folder on that machine. They say
where the run kept its saved answers and wrote its output; neither is a parameter of the method, and
neither changes a score.

**What follows from it.** The configuration hash in the run id (`3e835e18`) and `config_hash` in
`manifest.json` were computed over the configuration as the run wrote it, so the committed file does not
hash to them. The release archive of this run (`docs/RESULTS.md` F-19, sha256 `a6e2f4d7…`) keeps the
file as the run wrote it, and `python -m mmlsa reproduce` reads it from there.

**Status of the run.** It was made on the corpus before the review of #57 and the noise cleaning of
#63 (`docs/RESULTS.md` F-18, F-20), and is to be repeated on the corrected corpus. It stays here as the
record of that first run.
