import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from log_analyzer import analyze_logs


class AnalyzeLogsTest(unittest.TestCase):
    def run_analyzer(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.log"
            path.write_bytes(data)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                analyze_logs(path)
            return output.getvalue()

    def test_counts_messages(self):
        output = self.run_analyzer(b"x - INFO - a\nx - ERROR - b\n")
        self.assertIn("Total log messages: 2", output)

    def test_removes_escape_characters(self):
        output = self.run_analyzer(b"x - INFO - \x1b[31mred\xff\n")
        self.assertNotIn("\x1b", output)


if __name__ == "__main__":
    unittest.main()
