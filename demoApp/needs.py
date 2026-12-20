import csv
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFileDialog,QMessageBox,QWidget

import db
from needs_ui import Ui_NeedsPage
from ui_helpers import ERRORS,configure_table,fill_table,qty,warn


class NeedsPage(QWidget,Ui_NeedsPage):
    back_requested=pyqtSignal()

    def __init__(self,user_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.records=[]
        configure_table(self.needs_table,(0,5))
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.export_btn.clicked.connect(self.export)
        self.reload()

    def reload(self):
        try:
            self.records=db.load_needs(self.user_id)
            fill_table(self.needs_table,self.records,lambda r:(r["name"],r["unit"],qty(r["stock"]),qty(r["min_stock"]),qty(r["need"]),r["reason"]))
            self.count_lbl.setText(f"Продуктов к закупке: {len(self.records)}")
            self.export_btn.setEnabled(bool(self.records))
        except ERRORS as error:
            warn(self,error,"Ошибка формирования перечня")

    def export(self):
        filename,_=QFileDialog.getSaveFileName(self,"Сохранить перечень закупок","Потребность в закупках.csv","CSV (*.csv)")
        if not filename:
            return
        try:
            with open(filename,"w",encoding="utf-8-sig",newline="") as stream:
                writer=csv.writer(stream,delimiter=";")
                writer.writerow(["Продукт","Единица измерения","Текущий остаток","Минимальный запас","Требуется","Причина"])
                for r in self.records:
                    writer.writerow([r["name"],r["unit"],qty(r["stock"]),qty(r["min_stock"]),qty(r["need"]),r["reason"]])
            QMessageBox.information(self,"Перечень сохранён","Перечень закупок сохранён в CSV.")
        except OSError as error:
            warn(self,error,"Не удалось сохранить файл")
