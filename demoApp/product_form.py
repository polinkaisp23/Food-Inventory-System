from pathlib import Path
from PyQt6.QtCore import QDate,Qt,pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFileDialog,QWidget

import db
from product_form_ui import Ui_ProductForm
from ui_helpers import ERRORS,confirm,set_combo,warn


class ProductForm(QWidget,Ui_ProductForm):
    saved=pyqtSignal()
    back_requested=pyqtSignal()

    def __init__(self,user_id,product_id=None,parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.user_id=user_id
        self.product_id=product_id
        self.source_path=None
        self.clear_image=False
        self.photo=None
        self.page_title_lbl.setText("Добавление продукта" if product_id is None else "Редактирование продукта")
        self.delete_btn.setVisible(product_id is not None)
        self.delete_btn.setProperty("danger",True)
        self.id_le.setVisible(product_id is not None)
        self.id_lbl.setVisible(product_id is not None)
        self.category_cb.addItem("Выберите категорию",None)
        self.unit_cb.addItem("Выберите единицу измерения",None)
        for row in db.load_categories():
            self.category_cb.addItem(row["name"],row["id"])
        for row in db.load_units():
            self.unit_cb.addItem(row["name"],row["id"])
        self.expiry_de.setDate(QDate.currentDate())
        if product_id is not None:
            row=db.get_product(product_id)
            self.id_le.setText(str(row["id"]))
            self.name_le.setText(row["name"])
            set_combo(self.category_cb,row["category_id"])
            set_combo(self.unit_cb,row["unit_id"])
            self.stock_sb.setValue(row["stock"])
            self.min_stock_sb.setValue(row["min_stock"])
            self.price_sb.setValue(row["price"])
            self.expiry_de.setDate(QDate.fromString(row["expiry_date"],"yyyy-MM-dd"))
            self.photo=row["photo"]
        self.show_photo(db.product_photo(self.photo))
        self.browse_btn.clicked.connect(self.browse)
        self.clear_btn.clicked.connect(self.clear)
        self.save_btn.clicked.connect(self.save)
        self.delete_btn.clicked.connect(self.delete)
        self.back_btn.clicked.connect(self.back_requested.emit)

    def show_photo(self,path):
        pix=QPixmap(str(path))
        if pix.isNull():
            return False
        self.photo_lbl.setPixmap(pix.scaled(300,200,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        return True

    def browse(self):
        path,_=QFileDialog.getOpenFileName(self,"Выберите фото продукта","","Изображения (*.jpg *.jpeg *.png *.bmp *.webp)")
        if path:
            if not self.show_photo(path):
                warn(self,"Не удалось открыть выбранное изображение.")
                return
            self.source_path=Path(path)
            self.clear_image=False

    def clear(self):
        self.source_path=None
        self.clear_image=True
        self.show_photo(db.product_photo(None))

    def save(self):
        try:
            db.save_product(self.user_id,self.product_id,self.name_le.text(),self.category_cb.currentData(),self.unit_cb.currentData(),self.stock_sb.value(),self.min_stock_sb.value(),self.price_sb.value(),self.expiry_de.date().toString("yyyy-MM-dd"),self.source_path,self.clear_image)
        except ERRORS as error:
            warn(self,error,"Сохранение невозможно")
            return
        self.saved.emit()

    def delete(self):
        if self.product_id is None:
            return
        if not confirm(self,"Удаление продукта","Удалить продукт из базы? Действие необратимо."):
            return
        try:
            db.delete_product(self.user_id,self.product_id)
        except ERRORS as error:
            warn(self,error,"Удаление невозможно")
            return
        self.saved.emit()
