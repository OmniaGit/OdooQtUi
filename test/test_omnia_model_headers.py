# -*- coding: utf-8 -*-
# SPDX-FileCopyrightText: 2011-2026 OmniaSolutions and the OdooQtUi contributors
# SPDX-License-Identifier: Apache-2.0
#
# This file is part of OdooQtUi, released under the Apache License 2.0.
# Redistributions must keep the attribution in the NOTICE file.
# See the LICENSE and NOTICE files at the root of the project.

"""The text of the columns of an OmniaDataTable.

A table can give its columns a text to show (OmniaTableView.headersDescription,
by field name: the recover table of API names them as its form does). The
column filter keeps reading the field name (role 111), and a table that gives
no text shows the field names as before.

    cd OdooQtUi && python -m unittest discover -s test -p "test_*.py"

Qt (offscreen when there is no display), no server.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FIELD_NAME_ROLE = 111


def application():
    if not os.environ.get('DISPLAY') and not os.environ.get('WAYLAND_DISPLAY'):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        from PySide6 import QtWidgets
    except Exception:
        return None
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class OmniaModelHeaders(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if application() is None:
            raise unittest.SkipTest('PySide6 is not usable here')
        from OmniaQt.Widget.omniaDataTable import OmniaDataTable
        cls.OmniaDataTable = OmniaDataTable

    def headers(self, description):
        from PySide6 import QtCore
        table = self.OmniaDataTable()
        self.addCleanup(table.deleteLater)
        table.tableObj.header = ['recoveringTable', 'outValue']
        table.tableObj.data = [['aa', 'zz']]
        table.tableObj.headersDescription = description
        table.tableObj.populateModel()
        model = table.tableObj.proxyModel   # the sort proxy, as the header reads it
        return [(model.headerData(col, QtCore.Qt.Horizontal, QtCore.Qt.DisplayRole),
                 model.headerData(col, QtCore.Qt.Horizontal, FIELD_NAME_ROLE))
                for col in range(2)]

    def test_the_text_is_shown_the_filter_keeps_the_field(self):
        self.assertEqual(self.headers({'recoveringTable': 'Nome', 'outValue': 'Nome PLM'}),
                         [('Nome', 'recoveringTable'), ('Nome PLM', 'outValue')])

    def test_a_column_without_text_shows_its_field(self):
        self.assertEqual(self.headers({'outValue': 'Nome PLM'}),
                         [('recoveringTable', 'recoveringTable'), ('Nome PLM', 'outValue')])

    def test_no_text_as_before(self):
        self.assertEqual(self.headers({}),
                         [('recoveringTable', 'recoveringTable'), ('outValue', 'outValue')])


if __name__ == '__main__':
    unittest.main()
