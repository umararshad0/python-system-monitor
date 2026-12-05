# Python System Monitor

A lightweight Python system monitoring and log-analysis utility that collects host information, checks disk usage, records monitoring events, and summarizes log message severity.

## Problem Statement

Routine system checks often require manually gathering host details, reviewing resource usage, and examining log files. This makes it harder to maintain a consistent record of system status and quickly identify warning or error messages.

## Solution

Python System Monitor provides a simple local monitoring workflow through two independent scripts:

- **System Monitor:** Collects operating system, processor, architecture, CPU core, disk usage, and available macOS memory information.
- **Log Analyzer:** Reads the monitoring log, counts INFO, WARNING, and ERROR messages, and reports the total number of entries.

The implementation uses Python's standard library and does not require third-party packages.

## Architecture

```mermaid
flowchart LR
    Run[Run System Monitor] --> Collect[Collect Host and Disk Details]
    Collect --> Memory[Read macOS Memory Statistics]
    Collect --> Log[(logs/system-monitor.log)]
    Memory --> Log
    Log --> Analyze[Run Log Analyzer]
    Analyze --> Counts[Display Severity Counts]
```

The monitoring script collects system information and records events in a log file. The analyzer processes that file and summarizes messages by severity.

## Features

### System Monitor — `src/system_info.py`

- Displays the current date and time.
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
- Counts INFO, ERROR, and WARNING messages.
- Calculates the total number of log messages.
- Handles a missing log file.

## Technology Stack

- **Language:** Python 3
- **System Information:** Python standard library
- **Memory Reporting:** macOS `vm_stat`
- **Logging:** Python logging facilities
- **Environment Management:** Python virtual environment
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

Execute:

```bash
python src/log_analyzer.py
```

The analyzer reads `logs/system-monitor.log` and displays:

- INFO message count
- WARNING message count
- ERROR message count
- Total number of log messages

Run the system monitor at least once before executing the analyzer so that the log file exists.

## Validation

Compile both Python scripts to check their syntax:

```bash
python -m py_compile src/system_info.py src/log_analyzer.py
```

A successful execution completes without reporting Python syntax errors.

## Operational Workflow

1. Start the system monitor.
2. Collect host and filesystem information.
3. Retrieve macOS memory statistics when available.
4. Record monitoring events in the log file.
5. Run the log analyzer.
6. Review the severity counts and total messages.

## Limitations

- Memory reporting currently depends on macOS `vm_stat`; Linux memory reporting has not yet been implemented.
- The disk usage warning threshold is fixed at 80%.
- The utility reports system information but does not modify system settings or restart services.
- Log analysis counts messages using severity labels and does not perform advanced log parsing.
- The repository currently does not include screenshots.

## Potential Enhancements

- Add Linux memory reporting.
- Make disk warning thresholds configurable.
- Add CPU and memory usage thresholds.
- Support filtering logs by date and severity.
- Export monitoring summaries to CSV or JSON.
- Add automated tests for system information collection and log analysis.
- Introduce scheduled monitoring.

## Project Outcome

Python System Monitor combines local system information collection with file-based event logging and severity analysis. Its modular structure separates monitoring from log processing, providing a straightforward foundation for extending system visibility and reporting capabilities.

## Author

**Umar Arshad** · [GitHub](https://github.com/umararshad0)
