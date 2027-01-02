# Python System Monitor

A lightweight, cross-platform Python system monitoring and log-analysis utility that collects host information, monitors disk and memory usage, generates JSON reports, and analyzes log messages by severity.

## Problem Statement

Routine system checks often require manually gathering host details, reviewing resource usage, and examining logs. This makes it harder to maintain consistent monitoring records and quickly identify warning or error messages.

## Solution

Python System Monitor provides a local monitoring workflow through two independent scripts:

- **System Monitor:** Collects operating system, processor, architecture, CPU core, disk usage, and memory information.
- **Log Analyzer:** Reads monitoring logs, counts INFO, WARNING, and ERROR messages, and supports severity-based filtering and custom log file paths.

The implementation uses Python's standard library and requires no third-party packages for its core functionality.

## Architecture

```mermaid
flowchart LR
    Run[Run System Monitor] --> Collect[Collect Host Information]
    Collect --> Disk[Collect Disk Metrics]
    Collect --> Memory[Collect Memory Metrics]
    Disk --> Report[Generate JSON Report]
    Memory --> Report
    Collect --> Log[(Monitoring Log)]
    Report --> Output[Save JSON File]
    Log --> Analyze[Run Log Analyzer]
    Analyze --> Filter[Filter by Severity]
    Filter --> Counts[Display Severity Counts]
```

The monitoring script collects system information, records events in a log file, and optionally generates a JSON report. The analyzer processes the log file, summarizes messages by severity, and optionally filters displayed log entries.

## Features

### System Monitor — `src/system_info.py`

- Displays current date and time.
- Reports operating system and version.
- Displays processor information and machine architecture.
- Reports the number of CPU cores.
- Checks root filesystem usage.
- Supports configurable disk warning thresholds between 1% and 100%.
- Collects Linux memory statistics using `/proc/meminfo`.
- Collects macOS memory statistics using `vm_stat`.
- Generates timestamped JSON monitoring reports.
- Exports CPU, memory, disk, and system information.
- Creates the output directory automatically when required.
- Records monitoring events in a log file.

### Log Analyzer — `src/log_analyzer.py`

- Reads the system monitor log file.
- Counts INFO, WARNING, and ERROR messages.
- Calculates the total number of log messages.
- Filters displayed entries by severity.
- Supports custom log file paths.
- Handles missing log files gracefully.
- Provides command-line argument parsing.

## Technology Stack

- **Language:** Python 3
- **System Information:** Python standard library
- **Linux Memory Reporting:** `/proc/meminfo`
- **macOS Memory Reporting:** `vm_stat`
- **Disk Monitoring:** `df`
- **Report Export:** JSON
- **Logging:** Python logging facilities
- **CLI:** argparse
- **Testing:** pytest
- **Version Control:** Git and GitHub

## Requirements

- Python 3.12 or newer recommended.
- Linux or macOS for supported memory reporting.
- No external Python packages required for the monitoring implementation.
- pytest required for running automated tests.

## Project Structure

```text
python-system-monitor/
├── .github/
│   └── workflows/
│       └── tests.yml
├── src/
│   ├── system_info.py
│   └── log_analyzer.py
├── tests/
│   ├── test_system_info.py
│   └── test_log_analyzer.py
├── logs/
├── reports/
├── README.md
└── .gitignore
```

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/umararshad0/python-system-monitor.git
cd python-system-monitor
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install pytest:

```bash
python3 -m pip install pytest
```

## Running the System Monitor

Execute:

```bash
python3 src/system_info.py
```

The script displays system information and appends monitoring events to:

```text
logs/system-monitor.log
```

The `logs/` directory is created automatically when the monitor starts.

## Configurable Disk Threshold

Set a custom disk warning threshold:

```bash
python3 src/system_info.py --threshold 85
```

The threshold must be between 1 and 100. The default is 80%.

## JSON Report Generation

Generate a JSON monitoring report:

```bash
python3 src/system_info.py --output reports/system-report.json
```

Combine JSON export with a custom disk threshold:

```bash
python3 src/system_info.py --threshold 85 --output reports/system-report.json
```

The generated report contains:

- Timestamp with timezone.
- Operating system and version.
- Processor and machine architecture.
- CPU core count.
- Disk total, used, and available capacity.
- Disk usage percentage and warning threshold.
- Disk warning status.
- Available memory statistics for the supported operating system.

Validate the generated JSON:

```bash
python3 -m json.tool reports/system-report.json
```

## Running the Log Analyzer

Analyze the default monitoring log:

```bash
python3 src/log_analyzer.py
```

The analyzer displays:

- INFO message count.
- WARNING message count.
- ERROR message count.
- Total number of log messages.

Run the system monitor at least once before executing the analyzer so that the log file exists.

## Log Filtering

Filter displayed entries by severity:

```bash
python3 src/log_analyzer.py --severity INFO
```

```bash
python3 src/log_analyzer.py --severity WARNING
```

```bash
python3 src/log_analyzer.py --severity ERROR
```

The analyzer still reports the overall severity counts while filtering the displayed log entries.

## Custom Log File

Specify a different log file:

```bash
python3 src/log_analyzer.py --log-file /path/to/custom.log
```

Combine custom log paths with severity filtering:

```bash
python3 src/log_analyzer.py --log-file /path/to/custom.log --severity ERROR
```

## Command-Line Help

Display available options:

```bash
python3 src/system_info.py --help
```

```bash
python3 src/log_analyzer.py --help
```

## Automated Testing

Run the complete automated test suite:

```bash
python3 -m pytest -v
```

The tests cover:

- Linux memory parsing.
- Missing and invalid memory information.
- Disk usage threshold validation.
- JSON report generation.
- JSON file saving.
- Custom report thresholds.
- Disk metric parsing.
- Invalid disk command output.
- Log message counting.
- Unsafe input handling.

## Validation

Compile the Python scripts:

```bash
python3 -m py_compile src/system_info.py src/log_analyzer.py
```

Check repository changes:

```bash
git diff --check
```

A successful execution completes without Python syntax errors or Git whitespace problems.

## CI/CD

GitHub Actions automatically executes the test suite on supported operating systems.

The workflow validates Python syntax and runs automated tests to help maintain cross-platform compatibility.

## Operational Workflow

1. Start the system monitor.
2. Collect host and filesystem details.
3. Retrieve memory statistics.
4. Record monitoring events.
5. Optionally generate a JSON report.
6. Run the log analyzer.
7. Review severity counts.
8. Filter entries when investigating specific log levels.

## Limitations

- Memory metrics differ between operating systems because Linux and macOS expose different memory statistics.
- Disk monitoring currently focuses on the root filesystem (`/`).
- The tool reports system information but does not modify system settings or restart services.
- Log analysis uses severity labels and does not perform advanced log parsing.
- Severity filtering affects displayed entries, while summary counts remain global.

## Potential Enhancements

- Add CPU utilization monitoring.
- Add configurable memory warning thresholds.
- Support monitoring multiple filesystems.
- Add CSV report exports.
- Add historical monitoring and report comparisons.
- Add scheduled monitoring.
- Introduce additional system health checks.

## Project Outcome

Python System Monitor combines cross-platform system information collection, disk and memory monitoring, JSON report generation, file-based event logging, and severity-based log analysis.

Its modular architecture separates monitoring from log processing, providing a practical foundation for extending system visibility, automation, and reporting capabilities.

## Author

**Umar Arshad**

GitHub: https://github.com/umararshad0
