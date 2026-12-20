from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget

import db
from orders_ui import Ui_OrdersPage
from ui_helpers import ERRORS,configure_table,date_text,fill_table,money,warn


class OrdersPage(QWidget,Ui_OrdersPage):
    back_requested=pyqtSignal()
    order_requested=pyqtSignal()

    def __init__(self,user_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        configure_table(self.orders_table,(2,))
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.order_btn.clicked.connect(self.order_requested.emit)
        self.reload()

    def reload(self):
        try:
            rows=db.load_orders(self.user_id)
            fill_table(self.orders_table,rows,lambda r:(r["id"],date_text(r["created_at"],True),r["dishes"],money(r["total"])))
            self.count_lbl.setText(f"Всего заказов: {len(rows)}")
        except ERRORS as error:
            warn(self,error,"Ошибка загрузки заказов")
