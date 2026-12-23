"""Prueba del progreso de actualización sin crear ventanas reales."""

import os
import tempfile
import time
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

import main

app = QApplication.instance() or QApplication([])


class FakeDialog:
    def __init__(self):
        self.step = ""

    def set_step(self, text):
        self.step = text

    def close(self):
        pass

    def deleteLater(self):
        pass


class FakeButton:
    def set_state(self, state):
        self.last_state = state


class PopupStub:
    _update_started = time.monotonic()
    _finish_update = main.PopupWindow._finish_update

    def __init__(self):
        self._update_poll_timer = QTimer()
        self._update_dialog = FakeDialog()
        self.update_button = FakeButton()
        self.warnings = []
        self.resumed = False

    def resume_auto_hide(self):
        self.resumed = True


class UpdateProgressTests(unittest.TestCase):
    def test_running_then_done_clears_status(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "update_status.json")
            with patch.object(main, "UPDATE_STATUS_FILE", path), patch.object(
                main, "show_warning"
            ), patch.object(main.QTimer, "singleShot"):
                window = PopupStub()
                window._update_poll_timer.start()

                main.write_update_status("running", "Descargando WINWIZ...")
                main.PopupWindow._poll_update_status(window)
                self.assertEqual(window._update_dialog.step, "Descargando WINWIZ...")

                main.write_update_status("done", "listo")
                main.PopupWindow._poll_update_status(window)
                self.assertFalse(window._update_poll_timer.isActive())
                self.assertEqual(main.read_update_status(), {})
                self.assertTrue(window.resumed)

    def test_error_shows_message_and_keeps_app_open(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "update_status.json")
            with patch.object(main, "UPDATE_STATUS_FILE", path), patch.object(
                main, "show_warning"
            ) as warning, patch.object(main.QTimer, "singleShot"):
                window = PopupStub()
                main.write_update_status("error", "No se pudo instalar", "sin red")
                main.PopupWindow._poll_update_status(window)
                self.assertIn("sin red", warning.call_args[0][2])
                self.assertEqual(window.update_button.last_state, "available")
                self.assertEqual(main.read_update_status(), {})


if __name__ == "__main__":
    unittest.main()
