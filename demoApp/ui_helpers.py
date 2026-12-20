from datetime import datetime
import sqlite3

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QHeaderView,QMessageBox,QTableWidgetItem

ERRORS=(ValueError,sqlite3.Error,OSError)


def date_text(value,with_time=False):
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(value).strftime("%d.%m.%Y %H:%M" if with_time else "%d.%m.%Y")
    except (ValueError,TypeError):
        return str(value)


def qty(value):
    return f"{float(value):.3f}".rstrip("0").rstrip(".").replace(".",",")


def money(value):
    return f"{float(value):.2f}".replace(".",",")


def set_combo(combo,value):
    combo.setCurrentIndex(max(0,combo.findData(value)))


def selected_id(table):
    item=table.item(table.currentRow(),0)
    return item.data(Qt.ItemDataRole.UserRole) if item else None


def select_id(table,key):
    if key is not None:
        for i in range(table.rowCount()):
            if table.item(i,0).data(Qt.ItemDataRole.UserRole)==key:
                table.setCurrentCell(i,0)
                table.selectRow(i)
                return


def configure_table(table,stretch=()):
    header=table.horizontalHeader()
    header.setMinimumSectionSize(60)
    header.setMinimumHeight(42)
    header.setSectionsClickable(False)
    table.verticalHeader().hide()
    table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.verticalHeader().setMinimumSectionSize(42)
    table.setWordWrap(True)
    table.setStyleSheet("QTableWidget::item {padding: 4px;} QTableWidget::item:selected {background: #3D7A5E; color: white;}")
    for col in range(table.columnCount()):
        header.setSectionResizeMode(col,QHeaderView.ResizeMode.Stretch if col in stretch else QHeaderView.ResizeMode.ResizeToContents)


def fill_table(table,records,values,color_fn=None):
    key=selected_id(table)
    table.blockSignals(True)
    table.clearContents()
    table.setRowCount(len(records))
    table.clearSelection()
    for i,row in enumerate(records):
        color=color_fn(row) if color_fn else ("#EEF5EF" if i%2 else "#FFFFFF")
        for j,value in enumerate(values(row)):
            text=str(value if value is not None else "—")
            item=QTableWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole,row["id"])
            item.setBackground(QColor(color))
            item.setForeground(QColor("white" if color=="#2E8B57" else "#1B2B3D"))
            item.setToolTip(text)
            table.setItem(i,j,item)
    table.blockSignals(False)
    select_id(table,key)


def warn(parent,error,title="Ошибка"):
    QMessageBox.warning(parent,title,str(error))


def confirm(parent,title,text):
    return QMessageBox.question(parent,title,text,QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes


def normalize(value):
    return str(value or "").casefold().replace("ё","е")
