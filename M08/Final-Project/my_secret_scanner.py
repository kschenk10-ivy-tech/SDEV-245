
import argparse
import logging
import os
import re
import sys
from pathlib import Path


DEFAULT_REPORT = "Report-Findings.txt"

EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".env",
    "virtualenv",
    ".idea",
    ".vscode",
    ".pytest_cache",
    ".mypy_cache",
    "site-packages",
    "dist",
    "build"
}

EXCLUDED_EXTENSIONS = {
    ".exe", ".dll", ".so", ".dylib",
    ".bin", ".dat", ".db", ".sqlite",
    ".jpg", ".jpeg", ".png", ".gif",
    ".ico", ".bmp", ".webp",
    ".mp3", ".mp4", ".avi", ".mov",
    ".pdf", ".zip", ".tar", ".gz",
    ".7z", ".rar", ".pyc", ".class",
    ".woff", ".woff2", ".ttf", ".otf"
}

SECRET_PATTERNS = {
    "AWS Access Key":
        r"\bAKIA[0-9A-Z]{16}\b",

    "Google API Key":
        r"\bAIza[0-9A-Za-z\-_]{35}\b",

    "GitHub Token":
        r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,255}|github_pat_[A-Za-z0-9_]{20,255})\b",

    "Slack Token":
        r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b",

    "Generic API Key":
        r"""(?i)\b(?:api[_-]?key|apikey)\s*[:=]\s*['"]?([A-Za-z0-9_\-]{16,})""",

    "Password":
        r"""(?i)\b(?:password|passwd|pwd)\s*[:=]\s*['"]([^'"]{4,})['"]""",

    "Access Token":
        r"""(?i)\b(?:access[_-]?token|auth[_-]?token)\s*[:=]\s*['"]?([A-Za-z0-9._\-]{16,})""",

    "Bearer Token":
        r"\bBearer\s+[A-Za-z0-9._\-]{16,}",

    "Private Key":
        r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----",

    "JWT Token":
        r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\b",

    "Stripe Secret Key":
        r"\b(?:sk_live|rk_live)_[A-Za-z0-9]{20,}\b",

    "Generic Secret":
        r"""(?i)\b(?:secret|client_secret)\s*[:=]\s*['"]?([A-Za-z0-9_\-]{16,})"""
}



def configure_logging(verbose=True):
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        force=True
    )


logger = logging.getLogger("SecretScanner")



def compile_patterns():
    return {
        name: re.compile(pattern)
        for name, pattern in SECRET_PATTERNS.items()
    }



def should_skip_file(file_path):
    """Check whether a file should be excluded."""

    if file_path.suffix.lower() in EXCLUDED_EXTENSIONS:
        logger.debug("Skipping binary extension: %s", file_path)
        return True

    return False


def is_binary_file(file_path):
    """Detect binary content using a small file sample."""

    try:
        with file_path.open("rb") as file:
            sample = file.read(8192)

        return b"\0" in sample

    except OSError as error:
        logger.warning("Cannot inspect file %s: %s", file_path, error)
        return True



def scan_file(file_path, patterns):
    findings = []

    if should_skip_file(file_path):
        return findings

    if is_binary_file(file_path):
        logger.debug("Skipping binary file: %s", file_path)
        return findings

    logger.debug("Scanning file: %s", file_path)

    try:
        with file_path.open(
            "r",
            encoding="utf-8",
            errors="replace"
        ) as file:

            for line_number, line in enumerate(file, start=1):

                for secret_type, pattern in patterns.items():

                    for match in pattern.finditer(line):

                        findings.append({
                            "filename": str(file_path),
                            "line": line_number,
                            "type": secret_type,
                            "matched": match.group(0).strip()
                        })

                        logger.debug(
                            "Potential %s detected in %s:%d",
                            secret_type,
                            file_path,
                            line_number
                        )

    except (OSError, UnicodeError) as error:
        logger.warning("Could not scan %s: %s", file_path, error)

    return findings


def scan_directory(directory, patterns, report_path):
    """Recursively scan a directory while pruning excluded folders."""

    findings = []

    report_resolved = report_path.resolve()

    for root, dirs, files in os.walk(directory):

        # Prevent traversal into excluded directories
        dirs[:] = [
            directory_name
            for directory_name in dirs
            if directory_name not in EXCLUDED_DIRS
        ]

        for filename in files:

            file_path = Path(root) / filename

            # Never scan the generated report
            try:
                if file_path.resolve() == report_resolved:
                    continue
            except OSError:
                continue

            file_findings = scan_file(file_path, patterns)
            findings.extend(file_findings)

    return findings


def mask_secret(secret):
    """Redact sensitive values before displaying or saving."""

    if len(secret) <= 4:
        return "*" * len(secret)

    return secret[:4] + "*" * (len(secret) - 4)



def generate_report(findings, show_secrets=False):

    lines = [
        "=" * 65,
        "              HARDCODED SECRET SCAN REPORT",
        "=" * 65,
        "",
        f"Total findings: {len(findings)}",
        ""
    ]

    if not findings:
        lines.append("No potential secrets detected.")

    for index, finding in enumerate(findings, start=1):

        matched = finding["matched"]

        if not show_secrets:
            matched = mask_secret(matched)

        lines.extend([
            f"[{index}] Secret Type : {finding['type']}",
            f"    Filename    : {finding['filename']}",
            f"    Line Number : {finding['line']}",
            f"    Matched     : {matched}",
            "-" * 65
        ])

    return "\n".join(lines)


def save_report(report, output_path):

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_text(
            report,
            encoding="utf-8"
        )

        logger.info("Report saved: %s", output_path)

    except OSError as error:
        logger.error("Failed to save report: %s", error)
        raise


def get_scan_path(path_argument):

    if path_argument:
        return Path(path_argument).expanduser()

    if not sys.stdin.isatty():
        raise ValueError(
            "A scan path is required in non-interactive mode."
        )

    print("\n=== SECRET SCANNER ===")
    path = input("Enter file or directory path to scan: ").strip()

    if not path:
        raise ValueError("No path provided.")

    return Path(path).expanduser()


def confirm_secret_display():

    if not sys.stdin.isatty():
        raise ValueError(
            "--show-secrets requires an interactive confirmation."
        )

    print("\nWARNING: This will display actual secret values.")
    answer = input("Are you sure? (y/N): ").strip().lower()

    return answer in ("y", "yes")


def main():

    parser = argparse.ArgumentParser(
        description="Scan files and directories for hardcoded secrets."
    )

    parser.add_argument(
        "path",
        nargs="?",
        help="File or directory to scan. Prompts if omitted."
    )

    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_REPORT,
        help=f"Report output path (default: {DEFAULT_REPORT})"
    )

    parser.add_argument(
        "--show-secrets",
        action="store_true",
        help="Display unredacted secrets after confirmation."
    )

    parser.add_argument(
        "--no-verbose",
        action="store_true",
        help="Disable DEBUG-level logging."
    )

    args = parser.parse_args()

    configure_logging(verbose=not args.no_verbose)

    try:

        target = get_scan_path(args.path)
        target = target.resolve()

        if not target.exists():
            raise ValueError(f"Path does not exist: {target}")

        if not target.is_file() and not target.is_dir():
            raise ValueError(f"Invalid input path: {target}")

        show_secrets = False

        if args.show_secrets:
            show_secrets = confirm_secret_display()

            if not show_secrets:
                logger.info("Unredacted output cancelled.")

        output_path = Path(args.output).expanduser().resolve()

        logger.info("=" * 55)
        logger.info("Starting Secret Scanner")
        logger.info("Target: %s", target)
        logger.info("Report: %s", output_path)
        logger.info("=" * 55)

        patterns = compile_patterns()

        if target.is_file():
            if target == output_path:
                raise ValueError("Report path cannot overwrite the scanned file.")

            findings = scan_file(target, patterns)

        else:
            findings = scan_directory(
                target,
                patterns,
                output_path
            )

        logger.info("Scan completed.")
        logger.info("Total findings: %d", len(findings))

        report = generate_report(findings, show_secrets)

        print("\n" + report)

        save_report(report, output_path)

        # CI/CD exit codes:
        # 0 = No secrets found
        # 1 = Potential secrets found
        # 2 = Execution error

        if findings:
            logger.warning(
                "Potential secrets detected. Returning exit code 1."
            )
            return 1

        logger.info("No potential secrets found.")
        return 0

    except (ValueError, OSError) as error:
        logger.error("%s", error)
        return 2


if __name__ == "__main__":
    sys.exit(main())
