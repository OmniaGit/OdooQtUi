# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: 2011-2026 OmniaSolutions and the OdooQtUi contributors
# SPDX-License-Identifier: Apache-2.0
#
# This file is part of OdooQtUi, released under the Apache License 2.0.
# Redistributions must keep the attribution in the NOTICE file.
# See the LICENSE and NOTICE files at the root of the project.
"""setReportAction: the error dialogs get a button that hands the whole error
to the application's action; no action, or another type of message, no button."""
import os
import subprocess
import sys
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_PROBE = subprocess.call(
    [sys.executable, '-c',
     'import os;os.environ.setdefault("QT_QPA_PLATFORM","offscreen");'
     'from PySide6 import QtWidgets;QtWidgets.QApplication([])'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE)

LONG_BODY = '<pre>Traceback (most recent call last):\n  File "a.py", line 1\n%s\nZeroDivisionError</pre>' % ('x' * 400)


@unittest.skipIf(_PROBE, "no Qt that can open a window here")
class ReportAction(unittest.TestCase):

    def setUp(self):
        from PySide6 import QtWidgets
        from OdooQtUi.utils_odoo_conn import utilsUi
        self.QtWidgets = QtWidgets
        self.application = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        self.utilsUi = utilsUi
        self.addCleanup(utilsUi.setReportAction, None)
        self.sent = []

    def dialog(self, kind='ERROR', body=LONG_BODY, header='division by zero'):
        return self.utilsUi.AdvancedErrorPopUP(None, messageBody=body, mess_type=kind,
                                               short_text_header=header)

    def test_no_action_no_button(self):
        self.assertIsNone(self.dialog().reportButton)

    def test_error_has_the_button(self):
        self.utilsUi.setReportAction(self.sent.append, 'Send a report')
        dialog = self.dialog()
        self.assertEqual('Send a report', dialog.reportButton.text())

    def test_warning_and_info_have_none(self):
        self.utilsUi.setReportAction(self.sent.append)
        self.assertIsNone(self.dialog('WARNING').reportButton)
        self.assertIsNone(self.dialog('INFO').reportButton)

    def test_removed(self):
        self.utilsUi.setReportAction(self.sent.append)
        self.utilsUi.setReportAction(None)
        self.assertIsNone(self.utilsUi.reportAction())
        self.assertIsNone(self.dialog().reportButton)

    def test_click_sends_the_whole_error_and_closes(self):
        self.utilsUi.setReportAction(self.sent.append)
        dialog = self.dialog()
        dialog.show()
        dialog.reportButton.click()
        self.assertEqual(1, len(self.sent))
        text = self.sent[0]
        self.assertTrue(text.startswith('division by zero\n\n'), text[:60])
        self.assertIn('ZeroDivisionError', text)
        self.assertIn('x' * 400, text)
        self.assertNotIn('<pre>', text)
        self.assertFalse(dialog.isVisible())

    def test_short_error_without_header(self):
        self.utilsUi.setReportAction(self.sent.append)
        dialog = self.dialog(body='Short <b>error</b>', header='')
        dialog.reportButton.click()
        self.assertEqual(['Short error'], self.sent)

    def test_failing_action_is_shown_and_dialog_stays(self):
        def fail(text):
            raise RuntimeError('MultyCapture is not installed')
        self.utilsUi.setReportAction(fail)
        dialog = self.dialog()
        dialog.show()
        with mock.patch.object(self.QtWidgets.QMessageBox, 'warning') as warning:
            dialog.reportButton.click()
        self.assertIn('MultyCapture is not installed', warning.call_args.args[2])
        self.assertTrue(dialog.isVisible())
        dialog.close()


if __name__ == '__main__':
    unittest.main()
