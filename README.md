# fastplong

fastplong preprocesses long reads in FASTQ format and generates HTML and JSON quality reports.

fastplong is developed by the [fastplong project](https://github.com/OpenGene/fastplong). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `fastplong` · `0.7.1-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/fastplong/0.7.1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/fastplong) and [GHCR](https://github.com/taffish/fastplong/pkgs/container/fastplong).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**fastplong 0.7.1** offers two ways to process long reads. Select the program after the TAFFISH launcher.

- `fastplong` handles a FASTQ file or stream and writes HTML and JSON quality reports. It can also report on a run summary alone.
- `parallel.py` 0.0.1 processes a directory and builds a combined report. Duplicate filename stems can overwrite results, and a failed child process can go unreported.

Keep input and output paths separate. Overwrite protection does not cover every collision. Check each expected output even after a successful exit. Empty outputs can be invalid zero-byte gzip files. HTML charts may fetch external scripts.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install fastplong 0.7.1-r1
```

## Quick Start

Place the long-read FASTQ file `demo.fq` in a fresh writable directory with room for the filtered reads and both reports.

```sh
taf-fastplong-v0.7.1-r1 -i demo.fq -o out.fq --dont_overwrite
```

Inspect `out.fq` and open `fastplong.html`. Verify that `fastplong.json` is new and parses correctly, even if the command returns 0.

## Usage

### Start with a copy

With TAFFISH 0.13.0 and the matching local image, run `taf install --from .` at the root of your local checkout. To install the indexed release instead, run `taf install fastplong 0.7.1-r1`. The versioned command is `taf-fastplong-v0.7.1-r1`. The alias `taf-fastplong` can select a newer installed version. Check it with `--version`.

Work on disposable copies in a new, writable directory for each example. Keep the originals outside the output directory. Use distinct paths for every input, report, output and redirected stream, including paths reached through links.

```sh
taf-fastplong --help
taf-fastplong --version
taf-fastplong --compile -i demo.fq -o out.fq
taf-fastplong -- --help
taf-fastplong -- --version
taf-fastplong parallel.py -h
```

The first two commands query the wrapper. `--compile` prints the generated command. A leading `--` passes control to the native command parser, with command selection still active. For example, `taf-fastplong -- -h custom.html -i demo.fq` gives the HTML path to fastplong. A leading program name selects that program, including after `--`.

| Input or task | Example | Expected files or stream |
| --- | --- | --- |
| Plain file | `taf-fastplong -i demo.fq -o out.fq --dont_overwrite` | `out.fq`, `fastplong.json`, `fastplong.html` |
| Reports only | `taf-fastplong -i demo.fq` | The two default reports |
| Gzip file | `taf-fastplong -i demo.fq.gz -o out.fq.gz --failed_out failed.fq` | Gzip output, a separate file for failed records and reports |
| Stream | `taf-fastplong --stdin --stdout < demo.fq > stream.fq` | Passing records on stdout, diagnostics on stderr, reports on disk |
| Tab-separated summary | `taf-fastplong --ont_summary table.tsv -j run.json -h run.html` | Two named reports. Include `sequence_length_template` and `mean_qscore_template`. The sample table also contained `passes_filtering`. |
| File plus summary | `taf-fastplong -i demo.fq --ont_summary table.tsv` | Reports with both sets of statistics |
| Directory | `taf-fastplong parallel.py -i batch -o results -r reports -p 1` | One `STEM.clean.fastq.gz` per distinct stem, `NAME.json`, `NAME.html` and a shared `overall.html` |

In JSON, a summary table alone puts the run statistics at `summary.ont_sequencing_summary`. With both a file and the table, look for `ont_sequencing_summary` at the top level.

The program also offers sampling, filtering, record selection, trimming, splitting, masking and segmentation. Some selection modes read the input twice. Use a seekable file and check the native help for incompatible options. Optional files such as `--adapter_fasta` are user-supplied. The wrapper has no database installer, remote service, background job or persistent application cache. The tools use the working directory, explicit destinations and ordinary temporary storage.

### TAFFISH help

```sh
taf-fastplong-v0.7.1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/fastplong/0.7.1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Check results before reuse

**A zero exit code can accompany partial or stale files.** These observations came from isolated tests of the same upstream version and the packaged commands. After a failed check, set the partial files aside and retry from the protected copy in another empty directory.

| Command or condition | What can happen | How to check or avoid it |
| --- | --- | --- |
| `fastplong` with existing paths | Default writes can replace old results and destroy an input used as `-o` or `-j`. Giving `-h` and `-j` one name leaves only one file. | Keep all paths distinct. Use `--dont_overwrite` for ordinary named outputs. Shell redirection can truncate a file before the command starts. |
| `--split` or `--split_by_lines` | Existing numbered members can be overwritten despite `--dont_overwrite`. `--failed_out` may be silently omitted. Without `-o`, there may be only reports. Block boundaries affect part sizes. | Use `-o` and an empty destination, count every numbered member and check the combined totals. Make a separate unsplit run for failed records. |
| A `.gz` destination receives no records | The main output, `--failed_out`, a numbered part or a `parallel.py` result can be zero bytes even on exit 0. A zero-byte file has no gzip member and fails integrity checks. A valid member can decompress to empty content. | Check each file's size, gzip integrity and expected record count. Keep zero-byte files out of downstream tools. Handle confirmed empty sets separately. If records are missing, retry from a protected copy in a fresh directory. |
| Damaged FASTQ or summary rows | A length mismatch can stop the reader early and still yield reports and status 0. A malformed table row can disappear from the totals. A bad gzip header or missing required columns can produce a nonzero exit. | Check the input structure, stderr and totals independently. Summary-only use rejects `-o` and can ignore `--stdout` and `--failed_out`. |
| Invalid report destinations or titles | Missing or unwritable report paths can leave an absent or old report on exit 0. Double quotes in `-R` can produce invalid JSON. | Use a new writable directory and a simple title. Check both reports were freshly written and parse JSON before reuse. |
| Fixed trimming together with `-5` or `-3` | An immediately passing window can still remove extra characters at a trimmed end. In a 40-character check, fixed offsets of two per end left 36 characters, windows alone left 40 and the combination left 30. | For fixed offsets alone omit the window flags. Check lengths before and after. |
| `--break` or `--mask` | Upstream warns of substantial loss with `--break` and extra filtering with `--mask`. In one artificial test, masking extended beyond the low-quality region through the end of a record. Both native and wrapped runs changed its last 42 characters while record counts and lengths stayed the same. | Compare characters and positions with the protected original as well as counts and lengths. Avoid the affected mode if these changes are unacceptable. |
| `parallel.py` directory scan | The script processes matching files independently. Duplicate stems such as `a.fq` and `a.fastq` share one output. A second run can read old JSON or include old FASTQ output. | Use distinct stems, separate fresh input, output and report directories, and explicit `-p`. Check each expected file. |
| `parallel.py` child errors or empty selections | The script prints commands but hides child stderr and exit status. A child failure or an empty selection can yield only `overall.html` and exit 0. The script's own errors can still appear. Without matches, a missing report directory can cause exit 1. Invalid old JSON can also cause exit 1 after partial writes. | Match each expected output to the input list and inspect the aggregate. For missing results, run the main program on each affected copy in a new directory to see the error. |

The directory scan is top-level only. It matches lower-case `.fq`, `.fastq` and their `.gz` forms and skips names starting with `Undetermined`. It handles each file separately even when names suggest pairs. Without `-o` it produces reports only. Reports default to `-o` or, if absent, the input directory. The script copies its options before computing the stated CPU-based worker count. Give `-p` explicitly for predictable concurrency.

Use only trusted, simple names and arguments. TAFFISH 0.13.0 evaluates argument text in a shell. A single layer of quoting can split a name containing spaces or leave an unmatched apostrophe. For a trusted space in a main-program path, preserve POSIX quotes inside the argument, for example `taf-fastplong -i "'demo space.fq'" -o "'out file.fq'"`. Inspect `--compile` first. Avoid shell metacharacters.

**Check both stages of a directory run.** TAFFISH can split a multiword `-a` value before it reaches `parallel.py`. In one test the native script received `-w 1` as one argument and produced all files. With ordinary quoting through the wrapper, the printed child command lost the `1`. Only `overall.html` appeared and the script exited 0. Preserving inner POSIX quotes around that trusted value restored the per-file results.

The script then builds a command for another shell. Those inner quotes offer no protection for paths the script discovers. Avoid spaces, quotes and shell metacharacters throughout the directory tree and use only trusted values for `-a` and `-c`. Prefer running the main program per file. If using the script, compare the `--compile` preview and the printed child commands with the intended arguments, then verify each result.

Reports may contain paths and command arguments. Review them before sharing. Generating the reports worked offline. Opening the HTML may load scripts or styles from OpenGene, Plotly, jsDelivr or cdnjs. Charts may be unavailable offline. Use a viewer appropriate for the trust level of the input and the network policy.

## Technical Details

Release: [v0.7.1-r1](https://github.com/taffish/fastplong/tree/v0.7.1-r1) · [Package manifest](https://github.com/taffish/fastplong/blob/4707d596fa7891cadf8bf7a72e1c3913b4488bd9/taffish.toml) · Image: `ghcr.io/taffish/fastplong:0.7.1-r1`

<details>
<summary>Package overview</summary>

Use `taf-fastplong` to read a long-read FASTQ file, process a stream, or create JSON and HTML reports from a run summary. For a directory of files use `taf-fastplong parallel.py`. The image supplies the unmodified programs with their native defaults. Check how arguments reach each program and verify each output, especially for directory runs.

</details>

<details>
<summary>Runtime and coverage</summary>

The image is `ghcr.io/taffish/fastplong:0.7.1-r1`. Select the engine with `TAFFISH_CONTAINER_BACKEND=docker`, `podman` or `apptainer`. The current directory is available in the container. For read-only external files, set `TAFFISH_DOCKER_RUN_ARGS` or `TAFFISH_PODMAN_RUN_ARGS` to `--volume=/absolute/folder:/data:ro`, or `TAFFISH_APPTAINER_RUN_ARGS` to `--bind=/absolute/folder:/data:ro`. Read from `/data` and write to the working directory. Ensure the runtime user can read inputs and create outputs.

| Native image | Engines tested locally | Checks |
| --- | --- | --- |
| `linux/amd64` | Docker, Podman, Apptainer with a converted read-only SIF | Offline smoke, wrapper, plain and gzip files, pipes, summary, directory processing, mounts and failure cases. Docker also covered all 20 task groups. |
| `linux/arm64` | Docker and Podman on Apple silicon | Same shared checks using the native ARM image |

Local checks with synthetic inputs matched 19 of 20 initial expectations. The exception was combined trimming: the output contained 30 characters rather than the expected 36. Native and wrapped outputs matched in all five follow-up comparisons, including that case. Scientific performance, production loads, live chart rendering and every optional threshold combination were not separately validated.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

### Source and notices

The [v0.7.1 release](https://github.com/OpenGene/fastplong/releases/tag/v0.7.1) resolves to [b3b0da05c164959f7dc1762c0901f46975549c97](https://github.com/OpenGene/fastplong/tree/b3b0da05c164959f7dc1762c0901f46975549c97). The [Dockerfile](docker/Dockerfile) verifies the source archive and uses the upstream Makefile. Its install target supplies `fastplong`. The image also installs the documented, unmodified `parallel.py` 0.0.1 with execute permission and Debian's Python 3 interpreter for the `python` shebang.

The wrapper is [Apache-2.0](LICENSE). OpenGene distributes the software under [MIT](https://github.com/OpenGene/fastplong/blob/b3b0da05c164959f7dc1762c0901f46975549c97/LICENSE). See [third-party notices](docker/THIRD-PARTY.txt) and `/usr/local/share/fastplong/` inside the image.

The executable embeds reference data. The [upstream header](https://github.com/OpenGene/fastplong/blob/b3b0da05c164959f7dc1762c0901f46975549c97/src/knownadapters.h) credits a [compiled reference table](https://github.com/stephenturner/adapters/tree/93b5f910de15b8a72051377654fc8e89f4b4fd88). Some entries also appear in Trimmomatic, which has a [separate data notice](https://github.com/usadellab/Trimmomatic/blob/70cbe9987370cb5c4e06072af78c9c9eebfbb878/LICENSE). The overlap alone does not establish provenance, which terms apply, or whether redistribution is permitted.

Retain Debian package notices under `/usr/share/doc/<package>/copyright` and `/usr/share/common-licenses/`. Check source and notice obligations for the exact package versions before sharing any image. Run `dpkg-query -W -f='${binary:Package} ${source:Package} ${source:Version}\n'` inside the image for the source package list. The [Debian snapshot archive](https://snapshot.debian.org/) can help locate corresponding versions and Debian patches.

The upstream README cites the fastp papers by [Chen (2023)](https://doi.org/10.1002/imt2.107) and [Chen et al. (2018)](https://doi.org/10.1093/bioinformatics/bty560).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
