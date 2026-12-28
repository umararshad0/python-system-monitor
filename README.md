# Python System Monitor

A lightweight Python system monitoring and log-analysis utility that collects host information, checks disk usage, records monitoring events, and analyzes log messages by severity.

## Problem Statement

Routine system checks often require manually gathering host details, reviewing resource usage, and examining logs. This makes it harder to maintain consistent monitoring records and quickly identify warning or error messages.

## Solution

Python System Monitor provides a local monitoring workflow through two independent scripts:

- **System Monitor:** Collects operating system, processor, architecture, CPU core, disk usage, and macOS memory information.
- **Log Analyzer:** Reads monitoring logs, counts INFO, WARNING, and ERROR messages, and supports severity-based filtering and custom log file paths.

The implementation uses Python's standard library and requires no third-party packages.

## Architecture

```mermaid
flowchart LR
    Run[Run System Monitor] --> Collect[Collect Host and Disk Details]
    Collect --> Memory[Read macOS Memory Statistics]
    Collect --> Log[(logs/system-monitor.log)]
    Memory --> Log
    Log --> Analyze[Run Log Analyzer]
    Analyze --> Filter[Filter by Severity]
    Filter --> Counts[Display Severity Counts]
```

The monitoring script collects system information and records events in a log file. The analyzer processes that file, summarizes messages by severity, and optionally filters displayed log entries.

## Features

### System Monitor — `src/system_info.py`

- Displays current date and time.
- Reports operating system and version.
- Displays processor information and machine architecture.
- Reports the number of CPU cores.
- Checks root filesystem usage.
- Displays a warning when disk usage reaches or exceeds 80%.
- Collects macOS memory statistics using `vm_stat`.
- Records monitoring events in a log file.
- Creates the `logs/` directory automatically when required.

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
- **Memory Reporting:** macOS `vm_stat`
- **Logging:** Python logging facilities
- **CLI:** argparse
- **Version Control:** Git and GitHub

## Requirements

- Python 3
- macOS for the current memory-reporting implementation using `vm_stat`
- No external Python packages required

## Project Structure

```text
python-system-monitor/
├── src/
│   ├── system_info.py
│   └── log_analyzer.py
├── logs/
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

## Running the System Monitor

Execute:

```bash
python src/system_info.py
```

The script displays system information and appends monitoring events to:

```text
logs/system-monitor.log
```

The `logs/` directory is created automatically when the monitor starts.

## Running the Log Analyzer

Analyze the default monitoring log:

```bash
python src/log_analyzer.py
```

The analyzer displays:

- INFO message count
- WARNING message count
- ERROR message count
- Total number of log messages

Run the system monitor at least once before executing the analyzer so that the log file exists.

## Log Filtering

Filter displayed entries by severity:

```bash
python src/log_analyzer.py --severity INFO
```

```bash
python src/log_analyzer.py --severity WARNING
```

```bash
python src/log_analyzer.py --severity ERROR
```

The analyzer still reports the overall severity counts while filtering the displayed log entries.

## Custom Log File

Specify a different log file:

```bash
python src/log_analyzer.py --log-file /path/to/custom.log
```

Combine custom log paths with severity filtering:

```bash
python src/log_analyzer.py --log-file /path/to/custom.log --severity ERROR
```

## Command-Line Help

Display available options:

```bash
python src/log_analyzer.py --help
```

## Validation

Compile both Python scripts to check their syntax:

```bash
python -m py_compile src/system_info.py src/log_analyzer.py
```

Check repository changes:

```bash
git diff --check
```

A successful execution completes without reporting Python syntax errors or whitespace problems.

## Operational Workflow

1. Start the system monitor.
2. Collect host and filesystem details.
3. Retrieve macOS memory statistics when available.
4. Record monitoring events.
5. Run the log analyzer.
6. Review severity counts.
7. Filter entries when investigating specific log levels.

## Limitations

- Memory reporting currently depends on macOS `vm_stat`; Linux memory reporting has not yet been implemented.
- The disk warning threshold is fixed at 80%.
- The utility reports system information but does not modify system settings or restart services.
- Log analysis uses severity labels and does not perform advanced log parsing.
- Severity filtering affects displayed entries, while summary counts remain global.
- The repository currently does not include screenshots.

## Potential Enhancements

- Add Linux memory reporting.
- Make disk warning thresholds configurable.
- Add CPU and memory usage thresholds.
- Support filtering logs by date.
- Export monitoring summaries to CSV or JSON.
- Add automated tests for system information collection and log analysis.
- Introduce scheduled monitoring.

## Project Outcome

Python System Monitor combines local system information collection with file-based event logging and severity analysis. Its modular structure separates monitoring from log processing, providing a straightforward foundation for extending system visibility and reporting capabilities.

## Author

**Umar Arshad** · [GitHub](https://github.com/umararshad0)

## Automated Tests

```bash
python3 -m unittest discover -s tests -v
```
