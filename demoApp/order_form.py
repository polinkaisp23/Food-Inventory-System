from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QMessageBox,QWidget

import db
from order_form_ui import Ui_OrderForm
from ui_helpers import ERRORS,configure_table,fill_table,money,selected_id,warn


class OrderForm(QWidget,Ui_OrderForm):
    saved=pyqtSignal()
    back_requested=pyqtSignal()

    def __init__(self,user_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.available={r["id"]:r for r in db.load_menu() if r["available"]}
        self.basket={}
        self.dish_cb.addItem("Выберите блюдо",None)
        for row in self.available.values():
            self.dish_cb.addItem(f'{row["name"]} — {money(row["price"])} ₽',row["id"])
        configure_table(self.basket_table,(0,))
        self.add_btn.clicked.connect(self.add)
        self.remove_btn.clicked.connect(self.remove)
        self.save_btn.clicked.connect(self.save)
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.render()

    def add(self):
        key=self.dish_cb.currentData()
        if key is None:
            warn(self,"Выберите доступное блюдо.")
            return
        self.basket[key]=self.basket.get(key,0)+self.quantity_sb.value()
        self.render()

    def remove(self):
        key=selected_id(self.basket_table)
        if key is None:
            warn(self,"Выберите позицию заказа.")
            return
        self.basket.pop(key,None)
        self.render()

    def render(self):
        rows=[]
        for key,quantity in self.basket.items():
            row=self.available[key]
            rows.append({"id":key,"name":row["name"],"quantity":quantity,"price":row["price"],"sum":quantity*row["price"]})
        fill_table(self.basket_table,rows,lambda r:(r["name"],r["quantity"],money(r["price"]),money(r["sum"])))
        self.total_lbl.setText(f'Итого: {money(sum(r["sum"] for r in rows))} ₽')
        self.save_btn.setEnabled(bool(rows))
        self.remove_btn.setEnabled(bool(rows))

    def save(self):
        try:
            order_id=db.save_order(self.user_id,self.basket)
        except ERRORS as error:
            warn(self,error,"Заказ не сохранён")
            return
        QMessageBox.information(self,"Заказ оформлен",f"Заказ №{order_id} успешно зарегистрирован.")
        self.saved.emit()
