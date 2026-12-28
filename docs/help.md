taf-fastplong 0.7.1-r1
Read a long-read FASTQ file and write HTML and JSON quality reports.

Usage: taf-fastplong -i FILE [options]
  taf-fastplong -i demo.fq -o out.fq --dont_overwrite
  taf-fastplong -i demo.fq.gz -o out.fq.gz --failed_out failed.fq
  taf-fastplong --stdin --stdout < demo.fq > stream.fq
  taf-fastplong --ont_summary table.tsv -j run.json -h run.html

Use a fresh writable directory for each command. Keep a separate input
copy. With -i alone, expect fastplong.json and fastplong.html in the
working directory. Use -o for a FASTQ file and a .gz suffix to compress.
Use -j and -h to rename reports. Supply a tab-delimited run summary with
sequence_length_template and mean_qscore_template columns. It can also
accompany -i. A summary alone produces reports only. It rejects -o
and can ignore --stdout and --failed_out. Check the report totals.
Use --stdin in place of -i and --stdout in place of -o. Reports still
go to disk. Redirect the stream to a new path, never the input.

Check results before reusing them
  Outputs can overwrite inputs, each other or previous results. Use
  distinct paths, including reports and links. --dont_overwrite checks
  ordinary named targets. It cannot protect shell redirection or the
  numbered files produced by --split or --split_by_lines.
  For splitting supply -o, use an empty directory and check all numbered
  files. Counts can differ by block. Run separately without splitting
  for --failed_out, which can be silently omitted with either split mode.
  A .gz receiving no records can be 0 bytes and fail gzip checks even on
  exit 0. Check -o, --failed_out, split parts and parallel.py results.
  A valid empty member has a header. Check sizes, integrity and counts.
  Handle verified empty sets separately. Never pass on a 0-byte .gz file.
  A damaged FASTQ record may stop processing early with exit 0. Bad
  summary rows may be skipped. Check the input, stderr and totals.
  With fixed trimming and window cutting together, even an immediately
  passing window can remove extra characters. Check output lengths.
  For fixed offsets alone, omit -5 and -3. Keep a separate input copy.
  --break can discard much of a record. --mask can cause filtering.
  In one test, masking extended past the low-quality region to the end
  without changing counts or lengths. Compare characters and positions
  with the original. Avoid --mask if that change is unacceptable.
  Missing or read-only report paths can leave absent or stale reports
  even on exit 0. Check that both reports are new and parse the JSON.
  Double quotes in a title can break JSON. Use simple labels. Reports
  can include arguments and paths. HTML charts may fetch external scripts.
  If checks fail, retry from a protected copy in another empty directory.

Directory processing
  taf-fastplong parallel.py -i batch -o results -r reports -p 1
  taf-fastplong parallel.py -h

Set -p to control concurrency. The script processes top-level .fq, .fastq
and their .gz forms separately. It skips names starting with Undetermined.
Repeated stems can overwrite results. Expect STEM.clean.fastq.gz, NAME.json,
NAME.html and overall.html. Omit -o for reports only. Without -r, reports
go to the output directory if set, otherwise to the input directory.
Use fresh folders. Old JSON can enter the summary or break it after writes.
With no matches, a missing report folder can cause failure. No matches
or child errors can leave only overall.html on exit 0. The script prints
commands but hides child stderr and exit status. Its own errors can appear.
Check each result. Prefer running fastplong per file to see errors.
TAFFISH can split a multiword -a value before the script gets it. In one
test, ordinary quoting lost the 1 in -w 1 and left only overall.html on
exit 0. Inner POSIX quotes kept both words. Check --compile and printed
commands. The script's next shell can still split discovered paths. Avoid
spaces and quotes in paths. Use only trusted values for -a and -c.

Help and execution
  taf-fastplong --help
  taf-fastplong --version
  taf-fastplong --compile -i demo.fq -o out.fq
  taf-fastplong -- --help
  taf-fastplong -- --version

The first two query the wrapper. --compile shows the generated command.
Use -- before native --help, --version or leading -h FILE. A leading
program name selects a command even after --.
TAFFISH 0.13.0 interprets argument text again in a shell. Ordinary
quoting may split words or cause a syntax error. Prefer simple names.
For a trusted space in a main-program path, preserve inner POSIX quotes
as in taf-fastplong -i "'demo space.fq'" -o "'out file.fq'".
Inspect --compile first. Avoid shell metacharacters and untrusted text.

  TAFFISH_CONTAINER_BACKEND=docker taf-fastplong -- --version
  TAFFISH_CONTAINER_BACKEND=podman taf-fastplong -- --version
  TAFFISH_CONTAINER_BACKEND=apptainer taf-fastplong -- --version

Use the current directory for input and output. For an external folder,
set TAFFISH_DOCKER_RUN_ARGS or TAFFISH_PODMAN_RUN_ARGS to
--volume=/absolute/folder:/data:ro, or TAFFISH_APPTAINER_RUN_ARGS to
--bind=/absolute/folder:/data:ro. Read from /data and write elsewhere.
