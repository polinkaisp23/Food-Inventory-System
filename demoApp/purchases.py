from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget

import db
from purchases_ui import Ui_PurchasesPage
from ui_helpers import ERRORS,configure_table,confirm,date_text,fill_table,qty,selected_id,select_id,warn

COLORS={db.NEW:"#ADD8E6",db.IN_PROGRESS:"#FFD700",db.DONE:"#2E8B57",db.REJECTED:"#FF6347"}


class PurchasesPage(QWidget,Ui_PurchasesPage):
    back_requested=pyqtSignal()
    needs_requested=pyqtSignal()
    edit_requested=pyqtSignal(object)

    def __init__(self,user_id,role_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.role_id=role_id
        self.records={}
        self.status_records=db.load_statuses()
        self.add_btn.setVisible(role_id==db.ROLE_ADMIN)
        self.process_panel.setVisible(role_id==db.ROLE_MANAGER)
        configure_table(self.purchases_table,(1,5,6))
        self.back_btn.clicked.connect(self.back_requested.emit)
        self.needs_btn.clicked.connect(self.needs_requested.emit)
        self.add_btn.clicked.connect(lambda:self.edit_requested.emit(None))
        self.purchases_table.cellClicked.connect(self.row_clicked)
        self.purchases_table.currentCellChanged.connect(self.update_process)
        self.process_btn.clicked.connect(self.process)
        self.reload()

    def reload(self):
        try:
            rows=db.load_purchases(self.user_id)
            self.records={r["id"]:r for r in rows}
            fill_table(self.purchases_table,rows,lambda r:(r["id"],r["product_name"],f'{qty(r["quantity"])} {r["unit"]}',date_text(r["request_date"]),r["status"],r["responsible"],r["comment"]),lambda r:COLORS.get(r["status_id"],"#FFFFFF"))
            self.count_lbl.setText(f"Всего заявок: {len(rows)}")
            self.update_process()
        except ERRORS as error:
            warn(self,error,"Ошибка загрузки заявок")

    def row_clicked(self,row,_column):
        if self.role_id==db.ROLE_ADMIN:
            key=selected_id(self.purchases_table)
            if key is not None:
                self.edit_requested.emit(key)

    def update_process(self,*_):
        if self.role_id!=db.ROLE_MANAGER:
            return
        key=selected_id(self.purchases_table)
        row=self.records.get(key)
        self.process_cb.clear()
        if row is not None:
            allowed={db.NEW:(db.IN_PROGRESS,db.REJECTED),db.IN_PROGRESS:(db.DONE,db.REJECTED)}
            for status in self.status_records:
                if status["id"] in allowed.get(row["status_id"],()):
                    self.process_cb.addItem(status["name"],status["id"])
        self.process_btn.setEnabled(self.process_cb.count()>0)

    def process(self):
        key=selected_id(self.purchases_table)
        status=self.process_cb.currentData()
        if key is None or status is None:
            warn(self,"Выберите заявку и допустимый новый статус.")
            return
        if status in (db.DONE,db.REJECTED) and not confirm(self,"Подтверждение","Завершить обработку заявки выбранным статусом?"):
            return
        try:
            db.process_purchase(self.user_id,key,status)
        except ERRORS as error:
            warn(self,error,"Обработка невозможна")
            return
        self.reload()
        select_id(self.purchases_table,key)
