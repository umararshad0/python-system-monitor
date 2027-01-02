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
