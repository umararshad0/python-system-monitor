from pathlib import Path
import argparse


LOG_FILE = Path("logs/system-monitor.log")

SEVERITIES = ("INFO", "WARNING", "ERROR")


def analyze_logs(log_file=LOG_FILE, severity=None):
    counts = {level: 0 for level in SEVERITIES}
    total_messages = 0

    try:
        with open(log_file, "r", errors="replace") as file:
            for line in file:
                for level in SEVERITIES:
                    if f"- {level} -" in line:
                        counts[level] += 1
                        total_messages += 1

                        if severity is None or severity == level:
                            print("".join(c for c in line.strip() if c.isprintable()))

                        break

    except FileNotFoundError:
        print(f"Log file not found: {log_file}")
        return

    print("\n===== LOG ANALYSIS =====")

    for level, count in counts.items():
        print(f"{level} messages: {count}")

    print(f"Total log messages: {total_messages}")


def main():
    parser = argparse.ArgumentParser(
        description="Analyze system monitor logs by severity."
    )

    parser.add_argument(
        "--severity",
        choices=SEVERITIES,
        help="Filter displayed log entries by severity."
    )

    parser.add_argument(
        "--log-file",
        type=Path,
        default=LOG_FILE,
        help="Path to the log file."
    )

    args = parser.parse_args()

    analyze_logs(args.log_file, args.severity)


if __name__ == "__main__":
    main()
