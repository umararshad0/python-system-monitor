import logging
import platform
import os
import subprocess
import time
import re
import argparse
import json
from datetime import datetime
from pathlib import Path


def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "system-monitor.log"
    log_file.touch(mode=0o600, exist_ok=True)
    log_file.chmod(0o600)

    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def get_system_info():
    logging.info("Collecting system information")

    print("===== SYSTEM INFORMATION =====")
    print(f"Date and Time: {datetime.now()}")
    print(f"Operating System: {platform.system()}")
    print(f"OS Version: {platform.version()}")
    print(f"Machine: {platform.machine()}")
    print(f"Processor: {platform.processor()}")
    print(f"CPU Cores: {os.cpu_count()}")


def is_disk_usage_high(usage_percent, threshold=80):
    if not 1 <= threshold <= 100:
        raise ValueError("Threshold must be between 1 and 100.")
    if not 0 <= usage_percent <= 100:
        raise ValueError("Usage must be between 0 and 100.")
    return usage_percent >= threshold


def get_disk_info(threshold=80):
    if not 1 <= threshold <= 100:
        raise ValueError("Threshold must be between 1 and 100.")

    logging.info("Collecting disk information")

    try:
        result = subprocess.run(
            ["df", "-h", "/"],
            timeout=10,
            capture_output=True,
            text=True,
            check=True
        )

        print("\n===== DISK INFORMATION =====")
        print(result.stdout)

        capacity = result.stdout.splitlines()[1].split()[4]
        usage_percent = int(capacity.rstrip("%"))

        if is_disk_usage_high(usage_percent, threshold):
            print("WARNING: Disk usage is critically high!")
            logging.warning("Disk usage reached %s%%", usage_percent)
        else:
            print("Disk usage is within safe limits.")

    except (subprocess.CalledProcessError, subprocess.TimeoutExpired,
            IndexError, ValueError) as error:
        print(f"Disk information error: {error}")
        logging.error("Disk information failed: %s", error)


def parse_linux_memory(meminfo):
    memory = {}

    for line in meminfo.splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        parts = value.strip().split()

        if parts and parts[0].isdigit():
            memory[key] = int(parts[0])

    if "MemTotal" not in memory or "MemAvailable" not in memory:
        raise ValueError("Required memory information is missing.")

    total_kb = memory["MemTotal"]
    available_kb = memory["MemAvailable"]

    if total_kb <= 0 or not 0 <= available_kb <= total_kb:
        raise ValueError("Invalid memory statistics.")

    used_kb = total_kb - available_kb
    usage_percent = used_kb / total_kb * 100

    return {
        "total_mb": total_kb / 1024,
        "available_mb": available_kb / 1024,
        "used_mb": used_kb / 1024,
        "usage_percent": usage_percent,
    }


def get_linux_memory_info(meminfo_path="/proc/meminfo"):
    try:
        meminfo = Path(meminfo_path).read_text()
        return parse_linux_memory(meminfo)
    except (OSError, ValueError) as error:
        logging.error("Linux memory information failed: %s", error)
        raise


def get_macos_memory_info():
    result = subprocess.run(
        ["vm_stat"],
        timeout=10,
        capture_output=True,
        text=True,
        check=True
    )

    page_size = os.sysconf("SC_PAGE_SIZE")
    memory_stats = {}

    for line in result.stdout.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            value = value.strip().rstrip(".").replace(",", "")

            if value.isdigit():
                memory_stats[key.strip()] = int(value)

    return {
        "free_mb": memory_stats.get("Pages free", 0) * page_size / 1024**2,
        "active_mb": memory_stats.get("Pages active", 0) * page_size / 1024**2,
        "inactive_mb": memory_stats.get("Pages inactive", 0) * page_size / 1024**2,
        "wired_mb": memory_stats.get("Pages wired down", 0) * page_size / 1024**2,
    }


def get_memory_info():
    logging.info("Collecting memory information")

    try:
        system = platform.system()

        print("\n===== MEMORY INFORMATION =====")

        if system == "Linux":
            memory = get_linux_memory_info()

            print(f"Total Memory: {memory['total_mb']:.2f} MB")
            print(f"Used Memory: {memory['used_mb']:.2f} MB")
            print(f"Available Memory: {memory['available_mb']:.2f} MB")
            print(f"Memory Usage: {memory['usage_percent']:.2f}%")

            if memory["usage_percent"] >= 80:
                print("WARNING: Memory usage is critically high!")

        elif system == "Darwin":
            memory = get_macos_memory_info()

            for key, value in memory.items():
                print(f"{key.replace('_', ' ').title()}: {value:.2f} MB")

        else:
            print(f"Memory monitoring is not supported on {system}.")

    except (FileNotFoundError, subprocess.CalledProcessError,
            subprocess.TimeoutExpired, OSError, ValueError) as error:
        print(f"Memory information error: {error}")
        logging.error("Memory information failed: %s", error)



def is_cpu_usage_high(usage_percent, threshold=80):
    if not 1 <= threshold <= 100:
        raise ValueError("CPU threshold must be between 1 and 100.")
    if not 0 <= usage_percent <= 100:
        raise ValueError("CPU usage must be between 0 and 100.")
    return usage_percent >= threshold


def parse_macos_cpu_usage(output):
    matches = re.findall(
        r"CPU usage:\s*([\d.]+)% user,\s*([\d.]+)% sys,\s*([\d.]+)% idle",
        output
    )
    if not matches:
        raise ValueError("Could not parse macOS CPU statistics.")

    user, system, idle = map(float, matches[-1])
    if any(value < 0 or value > 100 for value in (user, system, idle)):
        raise ValueError("Invalid CPU statistics.")
    if abs(user + system + idle - 100) > 1:
        raise ValueError("CPU statistics do not total approximately 100%.")

    return user + system


def parse_linux_cpu_usage(first, second):
    def parse_snapshot(snapshot):
        line = next(
            (item for item in snapshot.splitlines() if item.startswith("cpu ")),
            None
        )
        if line is None:
            raise ValueError("Linux CPU statistics are missing.")

        values = [int(value) for value in line.split()[1:]]
        if len(values) < 4 or any(value < 0 for value in values):
            raise ValueError("Invalid Linux CPU statistics.")

        idle = values[3] + (values[4] if len(values) > 4 else 0)
        return sum(values), idle

    total1, idle1 = parse_snapshot(first)
    total2, idle2 = parse_snapshot(second)

    total_delta = total2 - total1
    idle_delta = idle2 - idle1

    if total_delta <= 0 or not 0 <= idle_delta <= total_delta:
        raise ValueError("Invalid CPU sampling interval.")

    return (total_delta - idle_delta) / total_delta * 100


def get_cpu_usage():
    system = platform.system()

    if system == "Darwin":
        result = subprocess.run(
            ["top", "-l", "2", "-n", "0", "-s", "1"],
            timeout=10,
            capture_output=True,
            text=True,
            check=True
        )
        return parse_macos_cpu_usage(result.stdout)

    if system == "Linux":
        first = Path("/proc/stat").read_text()
        time.sleep(1)
        second = Path("/proc/stat").read_text()
        return parse_linux_cpu_usage(first, second)

    raise OSError(f"CPU monitoring is not supported on {system}.")


def get_cpu_info(threshold=80):
    logging.info("Collecting CPU usage information")
    try:
        usage = get_cpu_usage()
        print("\n===== CPU INFORMATION =====")
        print(f"CPU Usage: {usage:.2f}%")

        if is_cpu_usage_high(usage, threshold):
            print("WARNING: CPU usage is critically high!")
            logging.warning("CPU usage reached %.2f%%", usage)
        else:
            print("CPU usage is within safe limits.")

    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"CPU information error: {error}")
        logging.error("CPU information failed: %s", error)

def get_disk_usage_info():
    result = subprocess.run(
        ["df", "-kP", "/"],
        timeout=10,
        capture_output=True,
        text=True,
        check=True
    )
    fields = result.stdout.splitlines()[-1].split()

    if len(fields) < 6 or not fields[4].endswith("%"):
        raise ValueError("Unexpected disk usage output.")

    total = int(fields[1]) * 1024
    used = int(fields[2]) * 1024
    free = int(fields[3]) * 1024
    usage_percent = int(fields[4].rstrip("%"))

    if total <= 0 or used + free > total:
        raise ValueError("Invalid disk usage statistics.")

    return {
        "mount_point": "/",
        "total_bytes": total,
        "used_bytes": used,
        "free_bytes": free,
        "usage_percent": usage_percent,
    }


def generate_system_report(threshold=80):
    if not 1 <= threshold <= 100:
        raise ValueError("Threshold must be between 1 and 100.")

    disk_usage = get_disk_usage_info()
    disk_percent = disk_usage["usage_percent"]

    report = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "system": {
            "operating_system": platform.system(),
            "os_version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_cores": os.cpu_count(),
        },
        "disk": {
            "mount_point": "/",
            "total_bytes": disk_usage["total_bytes"],
            "used_bytes": disk_usage["used_bytes"],
            "free_bytes": disk_usage["free_bytes"],
            "usage_percent": disk_percent,
            "warning_threshold_percent": threshold,
            "is_usage_high": is_disk_usage_high(disk_percent, threshold),
        },
        "memory": {},
    }

    try:
        if platform.system() == "Linux":
            report["memory"] = get_linux_memory_info()
        elif platform.system() == "Darwin":
            report["memory"] = get_macos_memory_info()
        else:
            report["memory"] = {"supported": False}
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        report["memory"] = {"error": str(error)}

    return report


def save_json_report(report, output_path):
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(report, indent=4, allow_nan=False) + "\n",
        encoding="utf-8"
    )

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Cross-platform system monitoring tool."
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=80,
        help="Disk usage warning threshold (1-100, default: 80)."
    )
    parser.add_argument(
        "--cpu-threshold",
        type=int,
        default=80,
        help="CPU usage warning threshold (1-100, default: 80)."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Save a system monitoring report as JSON."
    )
    args = parser.parse_args()

    if not 1 <= args.cpu_threshold <= 100:
        parser.error("CPU threshold must be between 1 and 100.")
    if not 1 <= args.threshold <= 100:
        parser.error("Threshold must be between 1 and 100.")

    setup_logging()
    logging.info("System monitoring started")

    get_system_info()
    get_disk_info(args.threshold)
    get_memory_info()
    get_cpu_info(args.cpu_threshold)

    if args.output:
        report = generate_system_report(args.threshold)
        saved_path = save_json_report(report, args.output)
        print(f"JSON report saved: {saved_path}")

    logging.info("System monitoring completed")


if __name__ == "__main__":
    main()
