from PyQt6.QtCore import QDate,pyqtSignal
from PyQt6.QtWidgets import QWidget

import db
from purchase_form_ui import Ui_PurchaseForm
from ui_helpers import ERRORS,confirm,set_combo,warn


class PurchaseForm(QWidget,Ui_PurchaseForm):
    saved=pyqtSignal()
    back_requested=pyqtSignal()

    def __init__(self,user_id,request_id=None,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.request_id=request_id
        self.page_title_lbl.setText("Добавление заявки" if request_id is None else "Редактирование заявки")
        self.delete_btn.setVisible(request_id is not None)
        self.delete_btn.setProperty("danger",True)
        self.product_cb.addItem("Выберите продукт",None)
        self.responsible_cb.addItem("Выберите ответственного",None)
        for row in db.load_products():
            self.product_cb.addItem(f'{row["name"]} ({row["unit"]})',row["id"])
        for row in db.load_staff():
            self.responsible_cb.addItem(row["full_name"],row["id"])
        for row in db.load_statuses():
            self.status_cb.addItem(row["name"],row["id"])
        self.date_de.setDate(QDate.currentDate())
        self.quantity_sb.setValue(1)
        self.id_le.setText("Автоматически")
        set_combo(self.status_cb,db.NEW)
        if request_id is not None:
            row=db.get_purchase(user_id,request_id)
            self.id_le.setText(str(row["id"]))
            set_combo(self.product_cb,row["product_id"])
            set_combo(self.responsible_cb,row["responsible_id"])
            set_combo(self.status_cb,row["status_id"])
            self.quantity_sb.setValue(row["quantity"])
            self.date_de.setDate(QDate.fromString(row["request_date"],"yyyy-MM-dd"))
            self.comment_te.setPlainText(row["comment"])
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.save_btn.clicked.connect(self.save)
        self.delete_btn.clicked.connect(self.delete)

    def save(self):
        try:
            db.save_purchase(self.user_id,self.request_id,self.product_cb.currentData(),self.quantity_sb.value(),self.date_de.date().toString("yyyy-MM-dd"),self.status_cb.currentData(),self.responsible_cb.currentData(),self.comment_te.toPlainText())
        except ERRORS as error:
            warn(self,error,"Сохранение невозможно")
            return
        self.saved.emit()

    def delete(self):
        if self.request_id is None or not confirm(self,"Удаление заявки","Удалить заявку на закупку? Действие необратимо."):
            return
        try:
            db.delete_purchase(self.user_id,self.request_id)
        except ERRORS as error:
            warn(self,error,"Удаление невозможно")
            return
        self.saved.emit()
