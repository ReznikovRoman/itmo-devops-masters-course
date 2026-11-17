-- Схема демо-приложения: интернет-магазин кофейного оборудования.

DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users (id),
    product_id INT NOT NULL REFERENCES products (id),
    quantity INT NOT NULL,
    order_date DATE NOT NULL
);

INSERT INTO users (username, password, email, is_admin) VALUES
    ('admin', 'S3cr3t_Adm1n_2024!', 'admin@coffeeshop.local', TRUE),
    ('anna', 'anna2023', 'anna@example.com', FALSE),
    ('boris', 'qwerty123', 'boris@example.com', FALSE),
    ('carla', 'carla_pass', 'carla@example.com', FALSE);

INSERT INTO products (name, category, price, stock) VALUES
    ('Эспрессо-машина Rocket', 'Machines', 89990.00, 4),
    ('Кофемолка Baratza', 'Grinders', 24990.00, 11),
    ('Турка медная 0.5л', 'Accessories', 1490.00, 37),
    ('Зерно Эфиопия Иргачиффе 1кг', 'Beans', 1290.00, 58),
    ('Зерно Бразилия Сантос 1кг', 'Beans', 990.00, 72),
    ('Темпер 58мм', 'Accessories', 2290.00, 19);

INSERT INTO orders (user_id, product_id, quantity, order_date) VALUES
    (2, 3, 1, '2025-03-01'),
    (2, 4, 2, '2025-03-01'),
    (3, 1, 1, '2025-03-05'),
    (3, 6, 1, '2025-03-05'),
    (4, 5, 3, '2025-04-02');
