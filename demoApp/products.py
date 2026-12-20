from datetime import date,timedelta

from PyQt6.QtCore import Qt,QSize,pyqtSignal
from PyQt6.QtGui import QIcon,QPixmap
from PyQt6.QtWidgets import QAbstractItemView,QHeaderView,QWidget

import db
from products_ui import Ui_ProductsPage
from ui_helpers import ERRORS,configure_table,date_text,fill_table,money,normalize,qty,set_combo,warn


def product_color(row):
    today=date.today()
    expiry=date.fromisoformat(row["expiry_date"])
    if expiry<today:
        return "#D3D3D3"
    if row["stock"]==0:
        return "#ADD8E6"
    if expiry<=today+timedelta(days=3):
        return "#FFD700"
    if row["stock"]<row["min_stock"]:
        return "#FF6347"
    return "#FFFFFF"


class ProductsPage(QWidget,Ui_ProductsPage):
    edit_requested=pyqtSignal(object)
    menu_requested=pyqtSignal()
    purchases_requested=pyqtSignal()
    orders_requested=pyqtSignal()

    def __init__(self,user_id,role_id,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.role_id=role_id
        self.records=[]
        self.visible_rows=[]
        self.filter_panel.setVisible(role_id!=db.ROLE_GUEST)
        self.add_btn.setVisible(role_id==db.ROLE_ADMIN)
        self.purchases_btn.setVisible(role_id in (db.ROLE_ADMIN,db.ROLE_MANAGER))
        self.orders_btn.setVisible(role_id==db.ROLE_EMPLOYEE)
        self.sort_cb.addItem("Без сортировки",None)
        self.sort_cb.addItem("По возрастанию","asc")
        self.sort_cb.addItem("По убыванию","desc")
        configure_table(self.products_table,(2,3))
        self.products_table.setIconSize(QSize(110,74))
        header=self.products_table.horizontalHeader()
        header.setSectionResizeMode(1,QHeaderView.ResizeMode.Fixed)
        self.products_table.setColumnWidth(1,124)
        self.products_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.products_table.verticalHeader().setDefaultSectionSize(86)
        if role_id==db.ROLE_GUEST:
            self.products_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.search_le.textChanged.connect(self.render)
        self.category_cb.currentIndexChanged.connect(self.render)
        self.sort_cb.currentIndexChanged.connect(self.render)
        self.menu_btn.clicked.connect(self.menu_requested.emit)
        self.purchases_btn.clicked.connect(self.purchases_requested.emit)
        self.orders_btn.clicked.connect(self.orders_requested.emit)
        self.add_btn.clicked.connect(lambda:self.edit_requested.emit(None))
        self.products_table.cellClicked.connect(self.row_clicked)
        self.reload()

    def reload(self):
        try:
            self.records=db.load_products()
            previous=self.category_cb.currentData()
            self.category_cb.blockSignals(True)
            self.category_cb.clear()
            self.category_cb.addItem("Все категории",None)
            for row in db.load_categories():
                self.category_cb.addItem(row["name"],row["id"])
            set_combo(self.category_cb,previous)
            self.category_cb.blockSignals(False)
            self.render()
        except ERRORS as error:
            self.category_cb.blockSignals(False)
            warn(self,error,"Ошибка загрузки продуктов")

    def render(self,*_):
        rows=list(self.records)
        if self.role_id!=db.ROLE_GUEST:
            category=self.category_cb.currentData()
            terms=normalize(self.search_le.text()).split()
            if category is not None:
                rows=[r for r in rows if r["category_id"]==category]
            if terms:
                rows=[r for r in rows if all(t in normalize(" ".join((r["name"],r["category"],r["unit"]))) for t in terms)]
            mode=self.sort_cb.currentData()
            if mode:
                rows.sort(key=lambda r:r["stock"],reverse=mode=="desc")
        self.visible_rows=rows
        fill_table(self.products_table,rows,lambda r:(r["id"],"",r["name"],r["category"],r["unit"],qty(r["stock"]),qty(r["min_stock"]),money(r["price"]),date_text(r["expiry_date"])),product_color)
        for i,row in enumerate(rows):
            path=db.product_photo(row["photo"])
            pix=QPixmap(str(path))
            if not pix.isNull():
                pix=pix.scaled(110,74,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
                self.products_table.item(i,1).setIcon(QIcon(pix))
                self.products_table.item(i,1).setToolTip(path.name)
        self.count_lbl.setText(f"Показано {len(rows)} из {len(self.records)} продуктов")

    def row_clicked(self,row,_column):
        if self.role_id==db.ROLE_ADMIN and 0<=row<len(self.visible_rows):
            self.edit_requested.emit(self.visible_rows[row]["id"])
