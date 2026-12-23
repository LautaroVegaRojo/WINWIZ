"""Tests del flujo de actualización: estado compartido con install.ps1."""

import os
import tempfile
import unittest
from unittest.mock import patch

import main


class UpdateStatusTests(unittest.TestCase):
    def test_roundtrip_and_clear(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "update_status.json")
            with patch.object(main, "UPDATE_STATUS_FILE", path):
                main.write_update_status("running", "Descargando…", "detalle")
                status = main.read_update_status()
                self.assertEqual(status["state"], "running")
                self.assertEqual(status["step"], "Descargando…")
                self.assertEqual(status["message"], "detalle")
                main.clear_update_status()
                self.assertEqual(main.read_update_status(), {})

    def test_corrupt_file_is_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "update_status.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("{ roto")
            with patch.object(main, "UPDATE_STATUS_FILE", path):
                self.assertEqual(main.read_update_status(), {})


class UpdateCommandTests(unittest.TestCase):
    def test_command_keeps_update_flags_and_reports_failures(self):
        command = main.build_update_command(
            [
                "https://raw.githubusercontent.com/LautaroVegaRojo/WINWIZ/main/install.ps1",
                "https://raw.githubusercontent.com/LautaroVegaRojo/WINWIZ/feature/frosted-glass/install.ps1",
            ],
            ["-FromUpdate", "-Branch", "feature/frosted-glass", "-StartWithWindows"],
            r"C:\Users\Lautaro\AppData\Local\Temp\update_status.json",
        )
        self.assertIn("-FromUpdate", command)
        self.assertIn("-Branch feature/frosted-glass", command)
        self.assertIn("-StartWithWindows", command)
        self.assertIn("Tls12", command)
        self.assertIn("ConvertTo-Json", command)
        self.assertIn("-match 'FromUpdate'", command)
        self.assertIn("/main/install.ps1'", command)
        self.assertIn("/feature/frosted-glass/install.ps1'", command)
        self.assertIn(r"'C:\Users\Lautaro\AppData\Local\Temp\update_status.json'", command)

    def test_ps_quote_escapes_single_quotes(self):
        self.assertEqual(main._ps_quote("C:\\a'b"), "'C:\\a''b'")


if __name__ == "__main__":
    unittest.main()
