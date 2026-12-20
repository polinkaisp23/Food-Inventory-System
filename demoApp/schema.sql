PRAGMA foreign_keys=ON;

CREATE TABLE roles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    full_name TEXT NOT NULL CHECK(length(trim(full_name))>0),
    login TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password TEXT NOT NULL CHECK(length(password)>0)
);
CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE units (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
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
CREATE TABLE dishes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    price REAL NOT NULL CHECK(price>=0 AND round(price,2)=price),
    available INTEGER NOT NULL CHECK(available IN (0,1))
);
CREATE TABLE dish_orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    created_at TEXT NOT NULL CHECK(datetime(created_at) IS NOT NULL)
);
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES dish_orders(id) ON DELETE RESTRICT,
    dish_id INTEGER NOT NULL REFERENCES dishes(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK(quantity>0 AND typeof(quantity)='integer'),
    unit_price REAL NOT NULL CHECK(unit_price>=0 AND round(unit_price,2)=unit_price),
    UNIQUE(order_id,dish_id)
);
CREATE TABLE purchase_statuses (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE purchase_requests (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity REAL NOT NULL CHECK(quantity>0 AND typeof(quantity) IN ('integer','real')),
    request_date TEXT NOT NULL CHECK(date(request_date) IS NOT NULL AND length(request_date)=10),
    status_id INTEGER NOT NULL REFERENCES purchase_statuses(id) ON DELETE RESTRICT,
    responsible_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    comment TEXT NOT NULL DEFAULT ''
);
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
