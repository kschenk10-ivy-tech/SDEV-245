# `my_secret_scanner.py`  

<p align="center">
  <img width="auto" height="auto" src="https://github.com/kschenk10-ivy-tech/SDEV-245/blob/main/M08/Final%20Project/Screenshots/py-scanner-screenshot.PNG?raw=true">
</p>

<p align="center">
  <img width="auto" height="auto" src="https://github.com/kschenk10-ivy-tech/SDEV-245/blob/main/M08/Final%20Project/Screenshots/py-scanner-screenshot-02.PNG?raw=true">
</p>

## Logic Overview

`my_secret_scanner.py` is a single-file Python CLI that detects hardcoded secrets in source code. The pipeline is:

```
argparse → resolve target → compile regex patterns
        → walk files (prune excluded dirs, skip binaries)
        → scan each line with regex → collect findings
        → format report → print + save → exit code
```

Each stage is isolated into a small function (`compile_patterns`, `scan_file`, `scan_directory`, `generate_report`, `save_report`) so the scanning logic is testable and the CLI entry point (`main`) stays focused on orchestration.

---

## Input Handling (File/Directory via CLI)

- `argparse` accepts an optional positional `path` argument. If omitted and the process is interactive (`sys.stdin.isatty()`), `get_scan_path()` prompts the user for a path. In non-interactive contexts (pipes/CI) it raises a clear error instead of hanging on `input()`.
- The path is expanded (`~`), resolved to an absolute `Path`, and validated: it must exist and be either a file or a directory.
- **File mode** → `scan_file()` is called directly.
- **Directory mode** → `scan_directory()` recursively walks with `os.walk()` and prunes excluded folders in-place (`dirs[:] = [...]`) so the traversal never descends into them.
- A safety check refuses to overwrite the scanned file if `--output` points at the same path (in file mode), and the generated report itself is skipped if it happens to live inside the scanned tree.

**CLI flags**

| Flag | Purpose |
|---|---|
| `path` (positional, optional) | File or directory to scan |
| `-o`, `--output` | Report path (default: `Report-Findings.txt`) |
| `--show-secrets` | Print unredacted matches after confirmation |
| `--no-verbose` | Disable DEBUG logging (verbose is on by default) |

---

## Regex-Based Secret Detection

Patterns live in a single `SECRET_PATTERNS` dict so detection rules are declarative and easy to extend. `compile_patterns()` pre-compiles every regex **once** and reuses the compiled objects across every line of every file  avoiding recompilation cost during a scan.

Twelve patterns are included (well above the minimum of 5), modeled on the community `regextokens` catalog (`https://github.com/odomojuli/regextokens`):

- **AWS Access Key**  `AKIA` + 16 uppercase alphanumerics
- **Google API Key**  `AIza` + 35 chars
- **GitHub Token**  `gh[pousr]_…` and fine-grained `github_pat_…`
- **Slack Token**  `xox[baprs]-…`
- **Stripe Secret Key**  `sk_live_` / `rk_live_`
- **JWT Token**  three base64url segments
- **Bearer Token**  `Bearer` + token body
- **Private Key**  `-----BEGIN … PRIVATE KEY-----` markers
- **Generic API Key**  `api_key`/`apikey = …`
- **Password**  quoted `password`/`passwd`/`pwd` values
- **Access Token**  `access_token`/`auth_token = …`
- **Generic Secret**  `secret`/`client_secret = …`

### Design notes:
- `\b` word boundaries prevent matching substrings inside unrelated identifiers.
- Generic patterns use a case-insensitive flag `(?i)` and require a key/value separator (`:` or `=`) plus a minimum length so trivial values are ignored.
- Private-key patterns match the **header line only** (the `-----BEGIN…` marker), which is enough signal for a report without flagging the entire key block.

---

## Output Report (Filename, Line, Match)

Every finding is a `dict` with a consistent shape:

```python
{
    "filename": str(file_path),
    "line": line_number,
    "type": secret_type,
    "matched": match.group(0).strip(),
}
```

`generate_report()` renders these into a human-readable text report with a header, total count, and a numbered block per finding:

```
[1] Secret Type : AWS Access Key
    Filename    : /path/to/config.py
    Line Number : 42
    Matched     : AKIA****************
```

**Secret redaction**  By default the matched value is masked via `mask_secret()`, keeping the first 4 characters and replacing the rest with `*`. This makes the report safe to share in tickets and logs. `--show-secrets` unmasks it, but only after `confirm_secret_display()` prompts for an interactive `y/N` confirmation; in non-interactive mode the flag is rejected, never silently honored.

The report is always printed to stdout **and** written to disk by `save_report()`, which creates parent directories (`mkdir(parents=True, exist_ok=True)`) and defaults to `Report-Findings.txt`.

---

## Logging & CLI Design

- `configure_logging()` uses `logging.basicConfig(..., force=True)`. **Verbose (DEBUG) logging is enabled by default**; `--no-verbose` lowers it to INFO.
- The `SecretScanner` logger emits:
  - `INFO`  start banner (target, report path), scan completion, total findings, report saved.
  - `DEBUG`  per-file "Scanning file: …", skipped binary/extension notices, individual detection events.
  - `WARNING`  unreadable files, potential secrets detected.
  - `ERROR`  fatal path/output errors.
- `argparse` provides `--help` with descriptions for every flag, a default shown in `--output` help text, and a clean error path  bad paths return exit code 2 rather than a traceback.
- `main()` returns an integer exit code instead of calling `sys.exit()` internally, which keeps it importable and testable; `sys.exit(main())` wraps it at the bottom.

---

## File Exclusions & Binary Handling

- **Excluded directories** (`EXCLUDED_DIRS`): `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `env`, `.env`, `virtualenv`, `.idea`, `.vscode`, `.pytest_cache`, `.mypy_cache`, `site-packages`, `dist`, `build`. Pruned during `os.walk()` so they are never traversed.
- **Excluded extensions** (`EXCLUDED_EXTENSIONS`): binaries, archives, media, fonts, compiled artifacts (`.exe`, `.so`, `.pdf`, `.png`, `.zip`, `.pyc`, etc.). Checked by `should_skip_file()`.
- **Content-based binary detection**: `is_binary_file()` reads the first 8 KB and skips the file if it contains a NUL byte  catching binaries that slipped through the extension filter. Files are read with `encoding="utf-8", errors="replace"` so non-UTF-8 text never aborts a scan.

---

## CI/CD Exit Codes & Interactive Prompts

**Exit codes** (safe to branch on in pipelines):

| Code | Meaning |
|---|---|
| `0` | Scan completed, **no** secrets found |
| `1` | Scan completed, potential secrets **detected** |
| `2` | Execution error (bad path, invalid target, I/O failure) |

<!--
Example CI step:

```bash
python my_secret_scanner.py src/ -o artifacts/secrets-report.txt
# 0 → pass, 1 → fail the job, 2 → misconfiguration
```
-->

**Interactive prompts** are only used when `sys.stdin.isatty()` is true:

- Missing path → prompt for input.
- `--show-secrets` → `y/N` confirmation before printing real values.

In non-interactive runs both paths fail fast with a clear error (exit code 2) instead of blocking on stdin  this keeps the tool usable in automated pipelines while retaining convenience for local use.

---

## Documentation

- Single-responsibility functions with docstrings (`should_skip_file`, `is_binary_file`, `scan_directory`, `mask_secret`).
- Type-agnostic `Path` usage throughout; `resolve()` is called defensively and guarded with `try/except OSError` around symlink/realpath edge cases.
- Broad `except (OSError, UnicodeError)` in `scan_file` means one unreadable file cannot abort a directory-wide scan.
- Configuration is centralized: adding a new pattern or excluded folder is a one-line edit in `SECRET_PATTERNS` or `EXCLUDED_DIRS`.
- Predictable logging format (`timestamp - LEVEL - message`) with a `force=True` reset so repeated invocations in tests don't duplicate handlers.
