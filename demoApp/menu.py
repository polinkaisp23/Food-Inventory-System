from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QAbstractItemView,QWidget

import db
from menu_ui import Ui_MenuPage
from ui_helpers import ERRORS,configure_table,fill_table,money,warn


class MenuPage(QWidget,Ui_MenuPage):
    back_requested=pyqtSignal()
    products_requested=pyqtSignal()
    order_requested=pyqtSignal()
    orders_requested=pyqtSignal()

    def __init__(self,user_id,role_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.role_id=role_id
        self.back_btn.setVisible(role_id==db.ROLE_GUEST)
        self.order_btn.setVisible(role_id==db.ROLE_EMPLOYEE)
        self.orders_btn.setVisible(role_id==db.ROLE_EMPLOYEE)
        configure_table(self.menu_table,(0,1))
        if role_id==db.ROLE_GUEST:
            self.menu_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.products_btn.clicked.connect(self.products_requested.emit)
        self.order_btn.clicked.connect(self.order_requested.emit)
        self.orders_btn.clicked.connect(self.orders_requested.emit)
        self.reload()

    def reload(self):
        try:
            rows=db.load_menu()
            fill_table(self.menu_table,rows,lambda r:(r["name"],r["description"],money(r["price"]),"В наличии" if r["available"] else "Недоступно"),lambda r:"#FFFFFF" if r["available"] else "#D3D3D3")
            self.count_lbl.setText(f"Всего блюд: {len(rows)}")
        except ERRORS as error:
            warn(self,error,"Ошибка загрузки меню")
