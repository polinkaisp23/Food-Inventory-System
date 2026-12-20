PRAGMA foreign_keys = OFF;
BEGIN TRANSACTION;
CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "categories" VALUES(1,'Мясо');
INSERT INTO "categories" VALUES(2,'Рыба');
INSERT INTO "categories" VALUES(3,'Овощи');
INSERT INTO "categories" VALUES(4,'Фрукты');
INSERT INTO "categories" VALUES(5,'Крупы');
INSERT INTO "categories" VALUES(6,'Молочные');
INSERT INTO "categories" VALUES(7,'Напитки');
INSERT INTO "categories" VALUES(8,'Другое');
CREATE TABLE dish_orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    created_at TEXT NOT NULL CHECK(datetime(created_at) IS NOT NULL)
);
INSERT INTO "dish_orders" VALUES(1,3,'2026-12-17 12:15:00');
INSERT INTO "dish_orders" VALUES(2,4,'2026-12-18 13:00:00');
INSERT INTO "dish_orders" VALUES(3,3,'2026-12-19 10:30:00');
CREATE TABLE dishes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    price REAL NOT NULL CHECK(price>=0 AND round(price,2)=price),
    available INTEGER NOT NULL CHECK(available IN (0,1))
);
INSERT INTO "dishes" VALUES(1,'Борщ','Первое блюдо, порция 250 г.',85.0,1);
INSERT INTO "dishes" VALUES(2,'Куриное филе с рисом','Горячее блюдо, порция 280 г.',165.0,1);
INSERT INTO "dishes" VALUES(3,'Рыба с картофелем','Горячее блюдо, порция 280 г.',195.0,1);
INSERT INTO "dishes" VALUES(4,'Салат овощной','Свежие овощи, порция 120 г.',65.5,1);
INSERT INTO "dishes" VALUES(5,'Каша рисовая','Завтрак, порция 200 г.',72.0,1);
INSERT INTO "dishes" VALUES(6,'Омлет','Завтрак, порция 150 г.',80.0,1);
INSERT INTO "dishes" VALUES(7,'Компот яблочный','Напиток, 200 мл.',35.0,1);
INSERT INTO "dishes" VALUES(8,'Чай','Напиток, 200 мл.',25.0,1);
INSERT INTO "dishes" VALUES(9,'Булочка','Выпечка, 80 г.',45.0,1);
INSERT INTO "dishes" VALUES(10,'Гречневая каша','Гарнир, порция 180 г.',60.0,0);
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES dish_orders(id) ON DELETE RESTRICT,
    dish_id INTEGER NOT NULL REFERENCES dishes(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK(quantity>0 AND typeof(quantity)='integer'),
    unit_price REAL NOT NULL CHECK(unit_price>=0 AND round(unit_price,2)=unit_price),
    UNIQUE(order_id,dish_id)
);
INSERT INTO "order_items" VALUES(1,1,1,1,85.0);
INSERT INTO "order_items" VALUES(2,1,2,1,165.0);
INSERT INTO "order_items" VALUES(3,1,7,1,35.0);
INSERT INTO "order_items" VALUES(4,2,3,2,195.0);
INSERT INTO "order_items" VALUES(5,2,8,2,25.0);
INSERT INTO "order_items" VALUES(6,3,5,1,72.0);
INSERT INTO "order_items" VALUES(7,3,6,1,80.0);
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(trim(name))>0),
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    unit_id INTEGER NOT NULL REFERENCES units(id) ON DELETE RESTRICT,
    stock REAL NOT NULL CHECK(stock>=0 AND typeof(stock) IN ('integer','real')),
    min_stock REAL NOT NULL CHECK(min_stock>=0 AND typeof(min_stock) IN ('integer','real')),
    price REAL NOT NULL CHECK(price>=0 AND typeof(price) IN ('integer','real') AND round(price,2)=price),
    expiry_date TEXT NOT NULL CHECK(date(expiry_date) IS NOT NULL AND length(expiry_date)=10),
    photo TEXT UNIQUE,
    CHECK(photo IS NULL OR photo LIKE 'media/%')
);
INSERT INTO "products" VALUES(1,'Куриное филе',1,1,18.5,10.0,320.5,'2026-12-21','media/01.jpg');
INSERT INTO "products" VALUES(2,'Лосось',2,1,4.2,5.0,690.0,'2026-12-25','media/02.jpg');
INSERT INTO "products" VALUES(3,'Картофель',3,1,45.0,20.0,40.5,'2027-01-18','media/03.jpg');
INSERT INTO "products" VALUES(4,'Морковь',3,1,0.0,8.0,45.0,'2027-01-06','media/04.jpg');
INSERT INTO "products" VALUES(5,'Яблоки',4,1,8.0,10.0,105.5,'2026-12-26','media/05.jpg');
INSERT INTO "products" VALUES(6,'Рис',5,1,25.0,10.0,92.0,'2027-04-18','media/06.jpg');
INSERT INTO "products" VALUES(7,'Молоко',6,2,12.0,10.0,82.5,'2026-12-20','media/07.jpg');
INSERT INTO "products" VALUES(8,'Масло сливочное',6,1,2.0,4.0,890.0,'2026-12-17','media/08.jpg');
INSERT INTO "products" VALUES(9,'Сок яблочный',7,2,25.0,10.0,99.9,'2027-01-13','media/09.jpg');
INSERT INTO "products" VALUES(10,'Мука пшеничная',8,1,14.0,8.0,60.0,'2027-03-19','media/10.jpg');
INSERT INTO "products" VALUES(11,'Помидоры',3,1,6.0,10.0,150.5,'2026-12-21','media/11.jpg');
INSERT INTO "products" VALUES(12,'Яйца куриные',8,3,60.0,30.0,12.5,'2027-01-08','media/12.jpg');
INSERT INTO "products" VALUES(13,'Гречневая крупа',5,1,0.0,10.0,89.0,'2027-06-17','media/13.jpg');
INSERT INTO "products" VALUES(14,'Чай чёрный',7,1,3.0,1.0,540.0,'2027-07-07','media/14.jpg');
INSERT INTO "products" VALUES(15,'Хлеб пшеничный',8,3,28.0,15.0,54.9,'2026-12-18','media/15.jpg');
INSERT INTO "products" VALUES(16,'Сметана',6,1,2.5,5.0,230.0,'2026-12-29','media/16.jpg');
CREATE TABLE purchase_requests (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity REAL NOT NULL CHECK(quantity>0 AND typeof(quantity) IN ('integer','real')),
    request_date TEXT NOT NULL CHECK(date(request_date) IS NOT NULL AND length(request_date)=10),
    status_id INTEGER NOT NULL REFERENCES purchase_statuses(id) ON DELETE RESTRICT,
    responsible_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    comment TEXT NOT NULL DEFAULT ''
);
INSERT INTO "purchase_requests" VALUES(1,2,8.0,'2026-12-17',1,2,'Пополнить запас рыбы');
INSERT INTO "purchase_requests" VALUES(2,4,15.0,'2026-12-18',2,2,'Морковь отсутствует');
INSERT INTO "purchase_requests" VALUES(3,5,12.0,'2026-12-14',3,5,'Поставка принята');
INSERT INTO "purchase_requests" VALUES(4,8,6.0,'2026-12-18',1,5,'Требуется заменить просроченную партию');
INSERT INTO "purchase_requests" VALUES(5,13,20.0,'2026-12-17',2,2,'Пополнить запас крупы');
INSERT INTO "purchase_requests" VALUES(6,1,10.0,'2026-12-15',3,2,'Закупка по недельному плану');
INSERT INTO "purchase_requests" VALUES(7,11,10.0,'2026-12-18',1,5,'Запас ниже минимума');
INSERT INTO "purchase_requests" VALUES(8,16,5.0,'2026-12-16',4,2,'Дублирующая заявка');
INSERT INTO "purchase_requests" VALUES(9,12,30.0,'2026-12-16',3,5,'Поступление яиц');
INSERT INTO "purchase_requests" VALUES(10,15,25.0,'2026-12-19',1,2,'Обновить партию хлеба');
CREATE TABLE purchase_statuses (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "purchase_statuses" VALUES(1,'Новая');
INSERT INTO "purchase_statuses" VALUES(2,'В работе');
INSERT INTO "purchase_statuses" VALUES(3,'Выполнена');
INSERT INTO "purchase_statuses" VALUES(4,'Отклонена');
CREATE TABLE roles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "roles" VALUES(1,'Администратор');
INSERT INTO "roles" VALUES(2,'Менеджер');
INSERT INTO "roles" VALUES(3,'Сотрудник');
CREATE TABLE units (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "units" VALUES(1,'кг');
INSERT INTO "units" VALUES(2,'л');
INSERT INTO "units" VALUES(3,'шт.');
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    full_name TEXT NOT NULL CHECK(length(trim(full_name))>0),
    login TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password TEXT NOT NULL CHECK(length(password)>0)
);
INSERT INTO "users" VALUES(1,1,'Кузнецова Анна Викторовна','admin','admin123');
INSERT INTO "users" VALUES(2,2,'Смирнов Алексей Петрович','manager','manager123');
INSERT INTO "users" VALUES(3,3,'Иванова Мария Сергеевна','employee','employee123');
INSERT INTO "users" VALUES(4,3,'Петров Дмитрий Игоревич','employee2','employee234');
INSERT INTO "users" VALUES(5,2,'Волкова Ольга Николаевна','manager2','manager234');
INSERT INTO "users" VALUES(6,1,'Романов Сергей Андреевич','admin2','admin234');
CREATE INDEX product_category_idx ON products(category_id);
CREATE INDEX purchase_product_idx ON purchase_requests(product_id);
CREATE INDEX order_items_order_idx ON order_items(order_id);
CREATE TRIGGER order_employee_insert BEFORE INSERT ON dish_orders
WHEN (SELECT role_id FROM users WHERE id=NEW.user_id) IS NOT 3
BEGIN
    SELECT RAISE(ABORT,'Only an employee can order dishes');
END;
CREATE VIEW product_summary AS
SELECT p.*, c.name AS category, u.name AS unit
FROM products p
JOIN categories c ON c.id=p.category_id
JOIN units u ON u.id=p.unit_id;
CREATE VIEW purchase_summary AS
SELECT r.*, p.name AS product_name, u.name AS unit, s.name AS status,
       usr.full_name AS responsible
FROM purchase_requests r
JOIN products p ON p.id=r.product_id
JOIN units u ON u.id=p.unit_id
JOIN purchase_statuses s ON s.id=r.status_id
JOIN users usr ON usr.id=r.responsible_id;
CREATE VIEW order_summary AS
SELECT o.id, o.user_id, u.full_name, o.created_at,
       GROUP_CONCAT(d.name || ' × ' || i.quantity, '; ') AS dishes,
       ROUND(SUM(i.quantity*i.unit_price),2) AS total
FROM dish_orders o
JOIN users u ON u.id=o.user_id
JOIN order_items i ON i.order_id=o.id
JOIN dishes d ON d.id=i.dish_id
GROUP BY o.id;
COMMIT;
PRAGMA foreign_keys = ON;
