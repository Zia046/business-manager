"""Searchable customer/supplier drop-down shared by several windows."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QCompleter, QDialog, QDialogButtonBox, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QVBoxLayout)

from ..services import masters


def make_party_combo(db, kind, select_id=None, include_walkin=False, combo=None) -> QComboBox:
    combo = combo or QComboBox()
    combo.setEditable(True)
    combo.setInsertPolicy(QComboBox.NoInsert)
    combo.setMinimumWidth(320)
    rows = [r for r in masters.search_parties(db, kind, "") if include_walkin or not r["is_walkin"]]
    rows.sort(key=lambda r: r["name"].lower())
    combo.blockSignals(True)
    combo.clear()
    for r in rows:
        combo.addItem(f"{r['name']}  (ID {r['id']})", r["id"])
    comp = QCompleter([combo.itemText(i) for i in range(combo.count())], combo)
    comp.setCaseSensitivity(Qt.CaseInsensitive)
    comp.setFilterMode(Qt.MatchContains)
    combo.setCompleter(comp)
    idx = combo.findData(select_id) if select_id else -1
    combo.setCurrentIndex(idx if idx >= 0 else -1)
    combo.blockSignals(False)
    return combo


def combo_party_id(combo):
    """Selected party id, also when the user typed the full label by hand."""
    pid = combo.currentData()
    if pid is None:
        i = combo.findText(combo.currentText(), Qt.MatchFixedString)
        pid = combo.itemData(i) if i >= 0 else None
    return pid


class PartyListDialog(QDialog):
    """'Select from List': every saved customer/supplier, searchable by name, phone or address.
    Returns the existing record's id in .selected_id (nothing is created here)."""

    def __init__(self, db, kind, parent=None):
        super().__init__(parent)
        self.db, self.kind, self.selected_id = db, kind, None
        self.setWindowTitle("Select " + kind.capitalize())
        self.resize(460, 480)
        lay = QVBoxLayout(self)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search by name, phone or address...")
        self.search.textChanged.connect(self._fill)
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda *_: self._accept())
        lay.addWidget(self.list, 1)
        self.count = QLabel()
        lay.addWidget(self.count)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self._accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self._fill()
        self.search.setFocus()

    def _fill(self, *_):
        self.list.clear()
        rows = masters.pick_parties(self.db, self.kind, self.search.text())
        for r in rows:
            extra = "   " + r["phone"] if r["phone"] else ""
            it = QListWidgetItem(f"{r['name']}{extra}")
            it.setData(Qt.UserRole, r["id"])
            self.list.addItem(it)
        self.count.setText(f"{len(rows)} found")
        if rows:
            self.list.setCurrentRow(0)

    def _accept(self):
        it = self.list.currentItem()
        if it is None:
            return
        self.selected_id = it.data(Qt.UserRole)
        self.accept()
