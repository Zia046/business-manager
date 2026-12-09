"""'Search' next to the customer box on the sale screen: every saved customer in one window.

Type a name, a mobile number or a customer ID (several words must all match, e.g. "ahmed 0300").
The list filters while you type; the whole list stays scrollable. Balances are read once when the
window opens (one query for all customers), so filtering thousands of customers is instant."""
import re

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout)

from ..services.common import r2
from .widgets import money

DUE_RED = "#C62828"
ADVANCE_GREEN = "#1E8E4E"
COLS = ["ID", "Customer", "Mobile", "Balance"]


def customer_rows(db):
    """Saved customers (walk-in first), each with its running balance: + = owes us, - = advance with us."""
    return db.query(
        "SELECT p.id, p.name, COALESCE(p.phone,'') AS phone, p.is_walkin, "
        "p.opening_balance + COALESCE(l.bal, 0) AS balance "
        "FROM parties p LEFT JOIN (SELECT party_id, SUM(debit-credit) AS bal FROM ledger GROUP BY party_id) l "
        "ON l.party_id = p.id WHERE p.kind='customer' AND p.active=1 "
        "ORDER BY p.is_walkin DESC, p.name COLLATE NOCASE")


def _digits(text) -> str:
    return re.sub(r"\D", "", text or "")


def matches(row, query: str) -> bool:
    """Every word typed must match the name, the mobile number (digits only) or the customer ID."""
    name = (row["name"] or "").lower()
    for word in query.lower().split():
        ok = word in name
        if not ok and _digits(word):
            ok = _digits(word) in _digits(row["phone"])
        if not ok and word.isdigit():
            ok = int(word) == row["id"]
        if not ok:
            return False
    return True


def balance_text(row):
    if row["is_walkin"]:
        return "Cash", "#6B7280"
    b = r2(row["balance"] or 0)
    if b > 0.004:
        return f"Due {money(b)}", DUE_RED
    if b < -0.004:
        return f"Advance {money(-b)}", ADVANCE_GREEN
    return money(0), "#111827"


class CustomerPickerDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.chosen = None                      # party id of the customer picked, else None
        self.rows = customer_rows(db)
        self.setWindowTitle("Search customer")
        self.resize(760, 520)
        lay = QVBoxLayout(self)
        self.search = QLineEdit(placeholderText="Search: customer name, mobile number or customer ID...")
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._pick_current)
        self.search.installEventFilter(self)    # Down arrow moves into the list
        lay.addWidget(self.search)

        self.table = QTableWidget(len(self.rows), len(COLS))
        self.table.setHorizontalHeaderLabels(COLS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.cellDoubleClicked.connect(lambda r, c: self._pick(r))
        self.table.installEventFilter(self)     # Enter picks the highlighted customer
        self._fill()
        lay.addWidget(self.table, 1)

        self.info = QLabel()
        self.info.setObjectName("subtitle")
        lay.addWidget(self.info)
        row = QHBoxLayout()
        ok = QPushButton("Select")
        ok.setDefault(True)
        ok.clicked.connect(self._pick_current)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        row.addStretch()
        row.addWidget(ok)
        row.addWidget(cancel)
        lay.addLayout(row)
        self._filter()
        self.search.setFocus()

    def _fill(self):
        self.table.setUpdatesEnabled(False)
        for i, r in enumerate(self.rows):
            text, color = balance_text(r)
            cells = [str(r["id"]), r["name"], r["phone"], text]
            for c, value in enumerate(cells):
                item = QTableWidgetItem(value)
                if c == 0:
                    item.setData(Qt.UserRole, r["id"])
                if c == 3:
                    item.setForeground(QColor(color))
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(i, c, item)
        self.table.setUpdatesEnabled(True)

    def _filter(self, *_):
        query = self.search.text().strip()
        shown = 0
        for i, r in enumerate(self.rows):
            hide = not matches(r, query)
            self.table.setRowHidden(i, hide)
            shown += 0 if hide else 1
        self.info.setText(f"Showing {shown} of {len(self.rows)} customers")
        first = self._first_visible()
        if first is not None:
            self.table.selectRow(first)

    def _first_visible(self):
        for i in range(self.table.rowCount()):
            if not self.table.isRowHidden(i):
                return i
        return None

    def _pick_current(self):
        row = self.table.currentRow()
        if row < 0 or self.table.isRowHidden(row):
            row = self._first_visible()
        if row is not None:
            self._pick(row)

    def _pick(self, row):
        if row is None or row < 0 or self.table.isRowHidden(row):
            return
        self.chosen = self.table.item(row, 0).data(Qt.UserRole)
        self.accept()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress:
            if obj is self.search and event.key() == Qt.Key_Down:
                self.table.setFocus()
                return True
            if obj is self.table and event.key() in (Qt.Key_Return, Qt.Key_Enter):
                self._pick_current()
                return True
        return super().eventFilter(obj, event)
