CREATE DATABASE IF NOT EXISTS cafetlu
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE cafetlu;

CREATE TABLE IF NOT EXISTS menu_categories (
    code VARCHAR(16) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

INSERT INTO menu_categories (code, name)
VALUES ('food', 'Đồ ăn'), ('drink', 'Đồ uống')
ON DUPLICATE KEY UPDATE code = menu_categories.code;

CREATE TABLE IF NOT EXISTS menu_items (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(32) CHARACTER SET ascii COLLATE ascii_general_ci NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    category_code VARCHAR(16) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    price_vnd INT NOT NULL,
    is_available BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_menu_items_category FOREIGN KEY (category_code)
        REFERENCES menu_categories (code),
    CONSTRAINT ck_menu_items_code CHECK (CHAR_LENGTH(TRIM(code)) > 0),
    CONSTRAINT ck_menu_items_name CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT ck_menu_items_price CHECK (price_vnd > 0),
    CONSTRAINT ck_menu_items_available CHECK (is_available IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS accounts (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) CHARACTER SET ascii COLLATE ascii_general_ci NOT NULL UNIQUE,
    password_hash VARCHAR(255) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    role ENUM('manager', 'staff') CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_accounts_username CHECK (CHAR_LENGTH(TRIM(username)) > 0),
    CONSTRAINT ck_accounts_hash CHECK (CHAR_LENGTH(TRIM(password_hash)) > 0),
    CONSTRAINT ck_accounts_role CHECK (role IN ('manager', 'staff')),
    CONSTRAINT ck_accounts_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS shifts (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    opened_by INT UNSIGNED NOT NULL,
    opened_at DATETIME(6) NOT NULL,
    closed_at DATETIME(6),
    open_cashier_id INT UNSIGNED
        GENERATED ALWAYS AS (CASE WHEN closed_at IS NULL THEN opened_by END) VIRTUAL,
    UNIQUE KEY uq_shifts_open_cashier (open_cashier_id),
    UNIQUE KEY uq_shifts_id_cashier (id, opened_by),
    CONSTRAINT fk_shifts_cashier FOREIGN KEY (opened_by)
        REFERENCES accounts (id),
    CONSTRAINT ck_shifts_time CHECK (closed_at IS NULL OR closed_at >= opened_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS orders (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    cashier_id INT UNSIGNED NOT NULL,
    paid_at DATETIME(6) NOT NULL,
    shift_id BIGINT UNSIGNED,
    INDEX idx_orders_paid_at (paid_at),
    CONSTRAINT fk_orders_cashier FOREIGN KEY (cashier_id)
        REFERENCES accounts (id),
    CONSTRAINT fk_orders_shift_cashier FOREIGN KEY (shift_id, cashier_id)
        REFERENCES shifts (id, opened_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS order_items (
    order_id BIGINT UNSIGNED NOT NULL,
    menu_item_id INT UNSIGNED NOT NULL,
    item_name VARCHAR(150) NOT NULL,
    quantity INT NOT NULL,
    unit_price_vnd INT NOT NULL,
    PRIMARY KEY (order_id, menu_item_id),
    CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES orders (id),
    CONSTRAINT fk_order_items_menu_item FOREIGN KEY (menu_item_id) REFERENCES menu_items (id),
    CONSTRAINT ck_order_items_name CHECK (CHAR_LENGTH(TRIM(item_name)) > 0),
    CONSTRAINT ck_order_items_quantity CHECK (quantity > 0),
    CONSTRAINT ck_order_items_price CHECK (unit_price_vnd > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
