from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon,QPixmap
from PyQt6.QtWidgets import QMainWindow

from auth import AuthPage
from products import ProductsPage
from product_form import ProductForm
from menu import MenuPage
from orders import OrdersPage
from order_form import OrderForm
from purchases import PurchasesPage
from purchase_form import PurchaseForm
from needs import NeedsPage
from mainwindow_ui import Ui_MainWindow
from db import BASE_DIR,ROLE_GUEST,ROLE_ADMIN,ROLE_MANAGER,ROLE_EMPLOYEE
from ui_helpers import ERRORS,confirm,warn

ROLE_NAMES={ROLE_ADMIN:"Администратор",ROLE_MANAGER:"Менеджер",ROLE_EMPLOYEE:"Сотрудник"}


class MainWindow(QMainWindow,Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowIcon(QIcon(str(BASE_DIR/"Icon.ico")))
        pix=QPixmap(str(BASE_DIR/"Icon.png"))
        if not pix.isNull():
            self.logo_lbl.setPixmap(pix.scaled(64,64,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        self.user_id=None
        self.role_id=ROLE_GUEST
        self.fio=""
        self.page_products=None
        self.page_menu=None
        self.page_orders=None
        self.page_purchases=None
        self.page_needs=None
        self.form_page=None
        self.page_auth=AuthPage(self)
        self.stacked_widget.addWidget(self.page_auth)
        self.page_auth.auth_success.connect(self.login)
        self.page_auth.guest_requested.connect(self.guest)
        self.logout_btn.clicked.connect(self.logout)
        self.header()
        self.show_page(self.page_auth,"Авторизация")
        screen=self.screen()
        if screen:
            available=screen.availableGeometry()
            self.resize(min(1360,available.width()),min(840,available.height()))
            self.move(available.center()-self.rect().center())

    def header(self):
        authorized=self.user_id is not None
        self.user_info_widget.setVisible(authorized)
        self.logout_btn.setVisible(authorized)
        self.fio_lbl.setText(self.fio)
        self.role_lbl.setText(ROLE_NAMES.get(self.role_id,""))
        self.user_info_widget.setMinimumWidth(max(self.fio_lbl.fontMetrics().horizontalAdvance(self.fio),self.role_lbl.fontMetrics().horizontalAdvance(self.role_lbl.text()))+10)

    def show_page(self,page,title):
        self.stacked_widget.setCurrentWidget(page)
        self.setWindowTitle(f"Столовая техникума — {title}")

    def dispose(self,page):
        if page is not None:
            self.stacked_widget.removeWidget(page)
            page.deleteLater()

    def clear_pages(self):
        for attr in ("form_page","page_products","page_menu","page_orders","page_purchases","page_needs"):
            self.dispose(getattr(self,attr))
            setattr(self,attr,None)

    def login(self,user_id,role_id,fio):
        if role_id not in ROLE_NAMES:
            warn(self,"Неизвестная роль пользователя.")
            return
        self.clear_pages()
        self.user_id=user_id
        self.role_id=role_id
        self.fio=fio
        self.header()
        self.open_products()

    def guest(self):
        self.clear_pages()
        self.user_id=None
        self.role_id=ROLE_GUEST
        self.fio=""
        self.header()
        self.open_menu()

    def logout(self):
        if self.form_page and not confirm(self,"Выход","Вернуться к авторизации? Несохранённые изменения будут потеряны."):
            return
        self.show_page(self.page_auth,"Авторизация")
        self.clear_pages()
        self.user_id=None
        self.role_id=ROLE_GUEST
        self.fio=""
        self.header()
        self.page_auth.reset_form()

    def open_products(self):
        try:
            if self.page_products is None:
                page=ProductsPage(self.user_id,self.role_id,self)
                page.menu_requested.connect(self.open_menu)
                page.orders_requested.connect(self.open_orders)
                page.purchases_requested.connect(self.open_purchases)
                page.edit_requested.connect(self.open_product_form)
                self.page_products=page
                self.stacked_widget.addWidget(page)
            else:
                self.page_products.reload()
            self.show_page(self.page_products,"Продукты питания")
        except ERRORS as error:
            warn(self,error)

    def open_menu(self):
        try:
            if self.page_menu is None:
                page=MenuPage(self.user_id,self.role_id,self)
                page.back_requested.connect(self.logout)
                page.products_requested.connect(self.open_products)
                page.order_requested.connect(lambda:self.open_order_form(self.open_menu))
                page.orders_requested.connect(self.open_orders)
                self.page_menu=page
                self.stacked_widget.addWidget(page)
            else:
                self.page_menu.reload()
            self.show_page(self.page_menu,"Меню")
        except ERRORS as error:
            warn(self,error)

    def open_orders(self):
        if self.role_id!=ROLE_EMPLOYEE:
            return
        try:
            if self.page_orders is None:
                page=OrdersPage(self.user_id,self)
                page.back_requested.connect(self.open_menu)
                page.order_requested.connect(lambda:self.open_order_form(self.open_orders))
                self.page_orders=page
                self.stacked_widget.addWidget(page)
            else:
                self.page_orders.reload()
            self.show_page(self.page_orders,"Мои заказы")
        except ERRORS as error:
            warn(self,error)

    def open_purchases(self):
        if self.role_id not in (ROLE_ADMIN,ROLE_MANAGER):
            return
        try:
            if self.page_purchases is None:
                page=PurchasesPage(self.user_id,self.role_id,self)
                page.back_requested.connect(self.open_products)
                page.needs_requested.connect(self.open_needs)
                page.edit_requested.connect(self.open_purchase_form)
                self.page_purchases=page
                self.stacked_widget.addWidget(page)
            else:
                self.page_purchases.reload()
            self.show_page(self.page_purchases,"Заявки на закупку")
        except ERRORS as error:
            warn(self,error)

    def open_needs(self):
        if self.role_id not in (ROLE_ADMIN,ROLE_MANAGER):
            return
        try:
            if self.page_needs is None:
                page=NeedsPage(self.user_id,self)
                page.back_requested.connect(self.open_purchases)
                self.page_needs=page
                self.stacked_widget.addWidget(page)
            else:
                self.page_needs.reload()
            self.show_page(self.page_needs,"Потребность в закупках")
        except ERRORS as error:
            warn(self,error)

    def open_form(self,factory,args,title,saved,back):
        if self.form_page is not None:
            return
        try:
            page=factory(*args,parent=self)
            self.form_page=page
            self.stacked_widget.addWidget(page)
            page.saved.connect(lambda:self.finish_form(saved))
            page.back_requested.connect(lambda:self.finish_form(back))
            self.show_page(page,title)
        except ERRORS as error:
            warn(self,error)

    def finish_form(self,back):
        page=self.form_page
        self.form_page=None
        back()
        self.dispose(page)

    def open_product_form(self,product_id):
        if self.role_id==ROLE_ADMIN:
            self.open_form(ProductForm,(self.user_id,product_id),"Редактор продукта",self.open_products,self.open_products)

    def open_purchase_form(self,request_id):
        if self.role_id==ROLE_ADMIN:
            self.open_form(PurchaseForm,(self.user_id,request_id),"Редактор заявки",self.open_purchases,self.open_purchases)

    def open_order_form(self,back):
        if self.role_id==ROLE_EMPLOYEE:
            self.open_form(OrderForm,(self.user_id,),"Создание заказа",self.open_orders,back)
