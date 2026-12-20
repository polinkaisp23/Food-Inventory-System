"""SQLite, права доступа и операции учёта продуктов."""
import math
import sqlite3
import sys
from contextlib import closing,contextmanager
from datetime import date,datetime
from pathlib import Path
from uuid import uuid4

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImageReader

BASE_DIR=Path(sys.executable).resolve().parent if getattr(sys,"frozen",False) else Path(__file__).resolve().parent
DB_PATH=BASE_DIR/"food.db"
MEDIA_DIR=BASE_DIR/"media"
ROLE_GUEST=0
ROLE_ADMIN=1
ROLE_MANAGER=2
ROLE_EMPLOYEE=3
NEW=1
IN_PROGRESS=2
DONE=3
REJECTED=4


def connect_db():
    connection=sqlite3.connect(DB_PATH.as_uri()+"?mode=rw",uri=True)
    connection.row_factory=sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


@contextmanager
def write_db():
    with closing(connect_db()) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            yield connection


def fetch_all(query,parameters=()):
    with closing(connect_db()) as connection:
        return connection.execute(query,parameters).fetchall()


def require_role(connection,user_id,*roles):
    row=connection.execute("SELECT id,role_id FROM users WHERE id=?",(user_id,)).fetchone()
    if row is None or row["role_id"] not in roles:
        raise ValueError("У вашей учётной записи нет права на это действие.")
    return row


def authenticate_user(login,password):
    rows=fetch_all("SELECT id,role_id,full_name FROM users WHERE login=? AND password=?",(login.strip(),password))
    return rows[0] if rows else None


def load_products():
    return fetch_all("SELECT * FROM product_summary ORDER BY id")


def get_product(product_id):
    rows=fetch_all("SELECT * FROM product_summary WHERE id=?",(product_id,))
    if not rows:
        raise ValueError("Продукт не найден. Обновите список.")
    return rows[0]


def load_categories():
    return fetch_all("SELECT * FROM categories ORDER BY id")


def load_units():
    return fetch_all("SELECT * FROM units ORDER BY id")


def load_statuses():
    return fetch_all("SELECT * FROM purchase_statuses ORDER BY id")


def load_staff():
    return fetch_all("SELECT id,full_name FROM users ORDER BY full_name")


def date_iso(value):
    try:
        return date.fromisoformat(str(value)).isoformat()
    except (ValueError,TypeError) as error:
        raise ValueError("Укажите корректную дату.") from error


def number(value,name,positive=False):
    try:
        value=float(value)
    except (ValueError,TypeError) as error:
        raise ValueError(f"{name}: введите число.") from error
    if not math.isfinite(value) or value<0 or positive and value==0:
        msg="положительным" if positive else "неотрицательным"
        raise ValueError(f"{name} должно быть {msg} числом.")
    return value


def media_path(relative):
    path=(BASE_DIR/str(relative)).resolve()
    if not path.is_relative_to(MEDIA_DIR.resolve()):
        raise ValueError("Некорректный путь к изображению.")
    return path


def product_photo(relative):
    if relative:
        try:
            path=media_path(relative)
            if path.is_file():
                return path
        except ValueError:
            pass
    return MEDIA_DIR/"picture.png"


def copy_photo(source):
    path=Path(source)
    if not path.is_file():
        raise ValueError("Выбранное изображение отсутствует.")
    reader=QImageReader(str(path))
    reader.setAutoTransform(True)
    image=reader.read()
    if image.isNull():
        raise ValueError("Выберите корректное изображение JPG, PNG или другого поддерживаемого формата.")
    if image.width()>300 or image.height()>200:
        image=image.scaled(300,200,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
    MEDIA_DIR.mkdir(parents=True,exist_ok=True)
    relative=f"media/product_{uuid4().hex[:16]}.jpg"
    target=media_path(relative)
    if not image.save(str(target),"JPG",92):
        target.unlink(missing_ok=True)
        raise ValueError("Не удалось сохранить изображение в папку media.")
    return relative


def remove_photo(relative):
    if relative:
        try:
            path=media_path(relative)
            if path.name!="picture.png":
                path.unlink(missing_ok=True)
        except (OSError,ValueError):
            pass


def save_product(user_id, product_id, name, category_id, unit_id,
                 stock, min_stock, price, expiry_date, source_path=None, clear_photo=False):
    name=name.strip()
    if not name:
        raise ValueError("Введите наименование продукта.")
    if category_id is None or unit_id is None:
        raise ValueError("Выберите категорию и единицу измерения.")
    stock=number(stock,"Остаток")
    min_stock=number(min_stock,"Минимальный запас")
    price=number(price,"Цена")
    if abs(price-round(price,2))>1e-8:
        raise ValueError("Цена может содержать не более двух знаков после запятой.")
    expiry_date=date_iso(expiry_date)
    if expiry_date<date.today().isoformat():
        raise ValueError("Срок годности не может быть в прошлом. Укажите актуальную дату.")
    new_photo=None
    old_photo=None
    delete_old=False
    try:
        with write_db() as connection:
            require_role(connection,user_id,ROLE_ADMIN)
            if product_id is not None:
                row=connection.execute("SELECT photo FROM products WHERE id=?",(product_id,)).fetchone()
                if row is None:
                    raise ValueError("Продукт не найден.")
                old_photo=row["photo"]
            photo=old_photo
            if source_path:
                new_photo=copy_photo(source_path)
                photo=new_photo
                delete_old=True
            elif clear_photo:
                photo=None
                delete_old=True
            values=(name,category_id,unit_id,stock,min_stock,price,expiry_date,photo)
            if product_id is None:
                product_id=connection.execute("SELECT COALESCE(MAX(id),0)+1 FROM products").fetchone()[0]
                connection.execute("""INSERT INTO products(id,name,category_id,unit_id,stock,min_stock,price,expiry_date,photo)
                                    VALUES(?,?,?,?,?,?,?,?,?)""",(product_id,*values))
            else:
                connection.execute("""UPDATE products SET name=?,category_id=?,unit_id=?,stock=?,min_stock=?,price=?,expiry_date=?,photo=?
                                    WHERE id=?""",(*values,product_id))
    except Exception:
        remove_photo(new_photo)
        raise
    if delete_old:
        remove_photo(old_photo)
    return product_id


def delete_product(user_id,product_id):
    with write_db() as connection:
        require_role(connection,user_id,ROLE_ADMIN)
        row=connection.execute("SELECT photo FROM products WHERE id=?",(product_id,)).fetchone()
        if row is None:
            raise ValueError("Продукт не найден.")
        if connection.execute("SELECT 1 FROM purchase_requests WHERE product_id=?",(product_id,)).fetchone():
            raise ValueError("Продукт присутствует в заявке на закупку. Удаление запрещено.")
        connection.execute("DELETE FROM products WHERE id=?",(product_id,))
        photo=row["photo"]
    remove_photo(photo)


def load_purchases(user_id):
    with closing(connect_db()) as connection:
        require_role(connection,user_id,ROLE_ADMIN,ROLE_MANAGER)
        return connection.execute("SELECT * FROM purchase_summary ORDER BY id DESC").fetchall()


def get_purchase(user_id,request_id):
    with closing(connect_db()) as connection:
        require_role(connection,user_id,ROLE_ADMIN,ROLE_MANAGER)
        row=connection.execute("SELECT * FROM purchase_summary WHERE id=?",(request_id,)).fetchone()
        if row is None:
            raise ValueError("Заявка не найдена.")
        return row


def save_purchase(user_id,request_id,product_id,quantity,request_date,status_id,responsible_id,comment):
    if product_id is None or status_id is None or responsible_id is None:
        raise ValueError("Выберите продукт, статус и ответственного сотрудника.")
    quantity=number(quantity,"Количество",True)
    request_date=date_iso(request_date)
    values=(product_id,quantity,request_date,status_id,responsible_id,comment.strip())
    with write_db() as connection:
        require_role(connection,user_id,ROLE_ADMIN)
        if request_id is None:
            request_id=connection.execute("SELECT COALESCE(MAX(id),0)+1 FROM purchase_requests").fetchone()[0]
            connection.execute("""INSERT INTO purchase_requests(id,product_id,quantity,request_date,status_id,responsible_id,comment)
                                  VALUES(?,?,?,?,?,?,?)""",(request_id,*values))
        else:
            result=connection.execute("""UPDATE purchase_requests SET product_id=?,quantity=?,request_date=?,status_id=?,responsible_id=?,comment=?
                                       WHERE id=?""",(*values,request_id))
            if result.rowcount!=1:
                raise ValueError("Заявка не найдена.")
    return request_id


def delete_purchase(user_id,request_id):
    with write_db() as connection:
        require_role(connection,user_id,ROLE_ADMIN)
        result=connection.execute("DELETE FROM purchase_requests WHERE id=?",(request_id,))
        if result.rowcount!=1:
            raise ValueError("Заявка не найдена.")


def process_purchase(user_id,request_id,new_status):
    with write_db() as connection:
        require_role(connection,user_id,ROLE_MANAGER)
        row=connection.execute("SELECT status_id FROM purchase_requests WHERE id=?",(request_id,)).fetchone()
        if row is None:
            raise ValueError("Заявка не найдена.")
        allowed={NEW:(IN_PROGRESS,REJECTED),IN_PROGRESS:(DONE,REJECTED)}
        if new_status not in allowed.get(row["status_id"],()):
            raise ValueError("Этот переход статуса недопустим.")
        # Обработка меняет только статус: фактическая приёмка и новый срок
        # отражаются администратором в карточке продукта.
        connection.execute("UPDATE purchase_requests SET status_id=? WHERE id=?",
                           (new_status,request_id))


def load_needs(user_id):
    with closing(connect_db()) as connection:
        require_role(connection,user_id,ROLE_ADMIN,ROLE_MANAGER)
        rows=connection.execute("SELECT * FROM product_summary ORDER BY name").fetchall()
    result=[]
    today=date.today().isoformat()
    for row in rows:
        expired=row["expiry_date"]<today
        usable=0 if expired else row["stock"]
        quantity=max(row["min_stock"]-usable,0)
        if quantity>0:
            record=dict(row)
            record["need"]=quantity
            record["reason"]="Срок годности истёк" if expired else "Ниже минимального запаса"
            result.append(record)
    return result


def load_menu():
    return fetch_all("SELECT * FROM dishes ORDER BY id")


def save_order(user_id,items):
    """Фиксирует блюда и цены на момент заказа."""
    if not items:
        raise ValueError("Добавьте хотя бы одно блюдо в заказ.")
    with write_db() as connection:
        require_role(connection,user_id,ROLE_EMPLOYEE)
        selected=[]
        for dish_id,quantity in items.items():
            if type(quantity) is not int or quantity<=0:
                raise ValueError("Количество порций должно быть положительным целым числом.")
            row=connection.execute("SELECT name,price,available FROM dishes WHERE id=?",(dish_id,)).fetchone()
            if row is None or not row["available"]:
                raise ValueError("Выбранное блюдо недоступно. Удалите его из заказа.")
            selected.append((dish_id,quantity,row["price"]))
        cursor=connection.execute("INSERT INTO dish_orders(user_id,created_at) VALUES(?,?)",
                                  (user_id,datetime.now().isoformat(sep=" ",timespec="seconds")))
        order_id=cursor.lastrowid
        for dish_id,quantity,price in selected:
            connection.execute("INSERT INTO order_items(order_id,dish_id,quantity,unit_price) VALUES(?,?,?,?)",
                               (order_id,dish_id,quantity,price))
    return order_id


def load_orders(user_id):
    with closing(connect_db()) as connection:
        require_role(connection,user_id,ROLE_EMPLOYEE)
        return connection.execute("SELECT * FROM order_summary WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall()
