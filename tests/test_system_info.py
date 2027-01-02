import pytest

from src.system_info import (
    parse_linux_memory,
    get_linux_memory_info,
)


SAMPLE_MEMINFO = """
MemTotal:       16384000 kB
MemFree:         2048000 kB
MemAvailable:    8192000 kB
Buffers:          512000 kB
Cached:          2048000 kB
"""


def test_linux_memory_parsing():
    result = parse_linux_memory(SAMPLE_MEMINFO)

    assert result["total_mb"] == 16000
    assert result["available_mb"] == 8000
    assert result["used_mb"] == 8000
    assert result["usage_percent"] == 50


def test_missing_memory_information():
    with pytest.raises(ValueError):
        parse_linux_memory("MemFree: 1000 kB")


def test_invalid_memory_values():
    invalid_data = """
MemTotal: 1000 kB
MemAvailable: 2000 kB
"""

    with pytest.raises(ValueError):
        parse_linux_memory(invalid_data)


def test_linux_memory_file(tmp_path):
    meminfo = tmp_path / "meminfo"
    meminfo.write_text(SAMPLE_MEMINFO)

    result = get_linux_memory_info(str(meminfo))

    assert result["usage_percent"] == 50


def test_disk_usage_below_threshold():
    from src.system_info import is_disk_usage_high
    assert is_disk_usage_high(50, 80) is False


def test_disk_usage_at_threshold():
    from src.system_info import is_disk_usage_high
    assert is_disk_usage_high(80, 80) is True


def test_disk_usage_above_threshold():
    from src.system_info import is_disk_usage_high
    assert is_disk_usage_high(90, 80) is True


def test_custom_disk_threshold():
    from src.system_info import is_disk_usage_high
    assert is_disk_usage_high(70, 70) is True


def test_invalid_disk_threshold():
    from src.system_info import is_disk_usage_high
    with pytest.raises(ValueError):
        is_disk_usage_high(50, 0)


def test_invalid_disk_usage():
    from src.system_info import is_disk_usage_high
    with pytest.raises(ValueError):
        is_disk_usage_high(110, 80)


def test_cpu_usage_below_threshold():
    from src.system_info import is_cpu_usage_high
    assert is_cpu_usage_high(50, 80) is False


def test_cpu_usage_at_threshold():
    from src.system_info import is_cpu_usage_high
    assert is_cpu_usage_high(80, 80) is True


def test_cpu_usage_above_threshold():
    from src.system_info import is_cpu_usage_high
    assert is_cpu_usage_high(95, 80) is True


def test_invalid_cpu_threshold():
    from src.system_info import is_cpu_usage_high
    with pytest.raises(ValueError):
        is_cpu_usage_high(50, 0)


def test_invalid_cpu_usage():
    from src.system_info import is_cpu_usage_high
    with pytest.raises(ValueError):
        is_cpu_usage_high(110, 80)


def test_parse_macos_cpu_usage():
    from src.system_info import parse_macos_cpu_usage

    output = (
        "CPU usage: 7.21% user, 10.99% sys, 81.78% idle\n"
        "CPU usage: 3.52% user, 2.26% sys, 94.21% idle\n"
    )
    assert parse_macos_cpu_usage(output) == pytest.approx(5.78)


def test_parse_macos_cpu_usage_missing_data():
    from src.system_info import parse_macos_cpu_usage
    with pytest.raises(ValueError):
        parse_macos_cpu_usage("No CPU statistics available")


def test_parse_linux_cpu_usage():
    from src.system_info import parse_linux_cpu_usage

    first = "cpu 100 0 50 850 0 0 0 0\n"
    second = "cpu 200 0 100 1700 0 0 0 0\n"

    assert parse_linux_cpu_usage(first, second) == pytest.approx(15.0)


def test_parse_linux_cpu_usage_missing_data():
    from src.system_info import parse_linux_cpu_usage

    with pytest.raises(ValueError):
        parse_linux_cpu_usage("invalid data", "invalid data")


def test_parse_linux_cpu_usage_invalid_interval():
    from src.system_info import parse_linux_cpu_usage

    first = "cpu 100 0 50 850 0 0 0 0\n"
    second = "cpu 100 0 50 850 0 0 0 0\n"

    with pytest.raises(ValueError):
        parse_linux_cpu_usage(first, second)
