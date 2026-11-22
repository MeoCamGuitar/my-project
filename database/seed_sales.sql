-- Dữ liệu giả lập cho DB dev/test. Chạy schema.sql và seed.sql trước.
USE cafetlu;

DROP TEMPORARY TABLE IF EXISTS demo_sale_schedule;
CREATE TEMPORARY TABLE demo_sale_schedule (
    sale_day DATE NOT NULL,
    paid_at DATETIME NOT NULL PRIMARY KEY,
    username VARCHAR(64) CHARACTER SET ascii COLLATE ascii_general_ci NOT NULL,
    food_code VARCHAR(32) CHARACTER SET ascii COLLATE ascii_general_ci NOT NULL,
    drink_code VARCHAR(32) CHARACTER SET ascii COLLATE ascii_general_ci NOT NULL,
    food_quantity INT NOT NULL,
    drink_quantity INT NOT NULL
) ENGINE=InnoDB;

-- 8 tuần. Khung giờ UTC tương ứng 09:00, 12:00, 13:00 và 15:00 ở Việt Nam.
INSERT INTO demo_sale_schedule
    (sale_day, paid_at, username, food_code, drink_code, food_quantity, drink_quantity)
WITH RECURSIVE days AS (
    SELECT 0 AS day_number, CAST('2026-09-07' AS DATE) AS sale_day
    UNION ALL
    SELECT day_number + 1, sale_day + INTERVAL 1 DAY
    FROM days
    WHERE day_number < 55
), slots AS (
    SELECT 2 AS utc_hour, 0 AS weekend_only
    UNION ALL SELECT 5, 0
    UNION ALL SELECT 6, 1
    UNION ALL SELECT 8, 0
)
SELECT
    days.sale_day,
    TIMESTAMP(days.sale_day) + INTERVAL slots.utc_hour HOUR,
    IF(MOD(days.day_number, 2) = 0, 'demo_staff_minh', 'demo_staff_linh'),
    CONCAT('FOOD', LPAD(1 + MOD(days.day_number + slots.utc_hour, 12), 3, '0')),
    CONCAT('DRINK', LPAD(1 + MOD(days.day_number * 5 + slots.utc_hour, 18), 3, '0')),
    1 + MOD(days.day_number + slots.utc_hour, 2),
    1 + MOD(days.day_number + slots.utc_hour, 3)
FROM days
CROSS JOIN slots
WHERE slots.weekend_only = 0 OR WEEKDAY(days.sale_day) >= 5;

START TRANSACTION;

-- Ba tài khoản dành riêng cho demo. Mật khẩu demo được ghi trong docs/database.md.
INSERT INTO accounts (username, password_hash, role)
VALUES
    ('demo_manager',
     'scrypt$32768$8$3$794c9a49b6f03e5d1095b4bcba8ee58a$2809a90a4f0ea8f940f0a880c711fdaa08c9492834a3dd4d0ec9007da2fc3760',
     'manager'),
    ('demo_staff_linh',
     'scrypt$32768$8$3$4cedb56363548ab04c740802fda16e7d$0e03c3559c720213040e38f693f8877af9431ed1b2bf03455b68c4fa72ed5260',
     'staff'),
    ('demo_staff_minh',
     'scrypt$32768$8$3$ea53058cfb30ca915daffa53a23bad3c$4bc7fad289175c195f84d7607892a88be91e2ffe27390773a200df2c6c8832c6',
     'staff')
ON DUPLICATE KEY UPDATE username = accounts.username;

INSERT INTO shifts (opened_by, opened_at, closed_at)
SELECT DISTINCT
    a.id,
    TIMESTAMP(schedule.sale_day) + INTERVAL 1 HOUR,
    TIMESTAMP(schedule.sale_day) + INTERVAL 9 HOUR
FROM demo_sale_schedule AS schedule
JOIN accounts AS a ON a.username = schedule.username
LEFT JOIN shifts AS existing
    ON existing.opened_by = a.id
    AND existing.opened_at = TIMESTAMP(schedule.sale_day) + INTERVAL 1 HOUR
WHERE existing.id IS NULL;

INSERT INTO orders (cashier_id, paid_at, shift_id)
SELECT a.id, schedule.paid_at, s.id
FROM demo_sale_schedule AS schedule
JOIN accounts AS a ON a.username = schedule.username
JOIN shifts AS s
    ON s.opened_by = a.id
    AND s.opened_at = TIMESTAMP(schedule.sale_day) + INTERVAL 1 HOUR
JOIN menu_items AS food ON food.code = schedule.food_code
JOIN menu_items AS drink ON drink.code = schedule.drink_code
LEFT JOIN orders AS existing
    ON existing.cashier_id = a.id AND existing.paid_at = schedule.paid_at
WHERE existing.id IS NULL;

INSERT INTO order_items (order_id, menu_item_id, item_name, quantity, unit_price_vnd)
SELECT
    o.id,
    m.id,
    m.name,
    CASE m.code WHEN schedule.food_code THEN schedule.food_quantity ELSE schedule.drink_quantity END,
    m.price_vnd
FROM demo_sale_schedule AS schedule
JOIN accounts AS a ON a.username = schedule.username
JOIN orders AS o ON o.cashier_id = a.id AND o.paid_at = schedule.paid_at
JOIN menu_items AS m ON m.code IN (schedule.food_code, schedule.drink_code)
ON DUPLICATE KEY UPDATE quantity = order_items.quantity;

COMMIT;
DROP TEMPORARY TABLE demo_sale_schedule;
