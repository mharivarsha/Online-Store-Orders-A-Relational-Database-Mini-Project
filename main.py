-- ============================================================
-- Online Store Orders - Mini Project (MySQL 8.0.16+)
-- Every statement is on ONE line so it can be copy-pasted.
-- ============================================================

-- 0. Create and select the database
CREATE DATABASE IF NOT EXISTS online_store;
USE online_store;

-- 1. Tables (parent tables first)
CREATE TABLE Customer (customer_id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, email VARCHAR(100) NOT NULL UNIQUE, phone VARCHAR(15), city VARCHAR(50));
CREATE TABLE Product (product_id INT PRIMARY KEY AUTO_INCREMENT, product_name VARCHAR(100) NOT NULL, price DECIMAL(10,2) NOT NULL CHECK (price > 0), stock INT NOT NULL CHECK (stock >= 0));
CREATE TABLE Orders (order_id INT PRIMARY KEY AUTO_INCREMENT, customer_id INT NOT NULL, order_date DATE NOT NULL DEFAULT (CURRENT_DATE), FOREIGN KEY (customer_id) REFERENCES Customer(customer_id));
CREATE TABLE Order_Item (order_id INT NOT NULL, product_id INT NOT NULL, qty INT NOT NULL CHECK (qty > 0), PRIMARY KEY (order_id, product_id), FOREIGN KEY (order_id) REFERENCES Orders(order_id), FOREIGN KEY (product_id) REFERENCES Product(product_id));

-- 2. Sample data
INSERT INTO Customer (name, email, phone, city) VALUES ('Aarav Sharma','aarav@example.com','9876500001','Bengaluru'), ('Priya Nair','priya@example.com','9876500002','Kochi'), ('Rahul Verma','rahul@example.com','9876500003','Delhi'), ('Sneha Iyer','sneha@example.com','9876500004','Chennai'), ('Karan Mehta','karan@example.com','9876500005','Mumbai');
INSERT INTO Product (product_name, price, stock) VALUES ('Laptop',55000.00,10), ('Wireless Mouse',700.00,50), ('Keyboard',1500.00,30), ('Headphones',2500.00,20), ('USB Cable',250.00,100), ('Webcam',3200.00,5);
INSERT INTO Orders (customer_id, order_date) VALUES (1,'2026-11-01'), (2,'2026-11-03'), (1,'2026-11-10'), (3,'2026-11-15'), (4,'2026-12-01');
INSERT INTO Order_Item (order_id, product_id, qty) VALUES (1,1,1), (1,2,2), (2,4,1), (2,5,3), (3,3,1), (3,2,1), (3,5,2), (4,6,2), (4,4,1), (5,2,4);

-- 3. Order total = SUM(qty * price) for every order
SELECT o.order_id, SUM(oi.qty * p.price) AS order_total FROM Orders o JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id GROUP BY o.order_id;

-- 4. Four-table join: Customer -> Orders -> Order_Item -> Product
SELECT c.name, o.order_id, o.order_date, p.product_name, oi.qty, p.price, (oi.qty * p.price) AS line_total FROM Customer c JOIN Orders o ON c.customer_id = o.customer_id JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id ORDER BY o.order_id;

-- 5. Order total together with customer name
SELECT o.order_id, c.name AS customer, o.order_date, SUM(oi.qty * p.price) AS order_total FROM Customer c JOIN Orders o ON c.customer_id = o.customer_id JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id GROUP BY o.order_id, c.name, o.order_date ORDER BY o.order_id;

-- 6. Total spending per customer
SELECT c.customer_id, c.name, SUM(oi.qty * p.price) AS total_spent FROM Customer c JOIN Orders o ON c.customer_id = o.customer_id JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id GROUP BY c.customer_id, c.name ORDER BY total_spent DESC;

-- 7. Customers who have never placed an order
SELECT c.customer_id, c.name FROM Customer c LEFT JOIN Orders o ON c.customer_id = o.customer_id WHERE o.order_id IS NULL;

-- 8. Best-selling products (units sold)
SELECT p.product_name, SUM(oi.qty) AS units_sold FROM Product p JOIN Order_Item oi ON p.product_id = oi.product_id GROUP BY p.product_id, p.product_name ORDER BY units_sold DESC;

-- 9. Low-stock products (fewer than 10 units)
SELECT product_id, product_name, stock FROM Product WHERE stock < 10;

-- 10. Number of items and orders per customer
SELECT c.name, COUNT(DISTINCT o.order_id) AS total_orders, SUM(oi.qty) AS total_items FROM Customer c JOIN Orders o ON c.customer_id = o.customer_id JOIN Order_Item oi ON o.order_id = oi.order_id GROUP BY c.customer_id, c.name;

-- 11. TRANSACTION: place an order, reduce stock, ROLLBACK if any item is out of stock
-- (Stock can never go below 0 because of CHECK (stock >= 0); the violation triggers the handler.)
-- In the mysql command line, run "DELIMITER //" first, end the next statement with "//", then "DELIMITER ;".
-- In MySQL Workbench / phpMyAdmin you can paste the one-liner as it is.
DROP PROCEDURE IF EXISTS place_order;
CREATE PROCEDURE place_order(IN p_cust INT, IN p1 INT, IN q1 INT, IN p2 INT, IN q2 INT) BEGIN DECLARE v_oid INT; DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SELECT 'FAILED: item out of stock, ROLLBACK done' AS status; END; START TRANSACTION; INSERT INTO Orders(customer_id) VALUES (p_cust); SET v_oid = LAST_INSERT_ID(); INSERT INTO Order_Item VALUES (v_oid, p1, q1); UPDATE Product SET stock = stock - q1 WHERE product_id = p1; INSERT INTO Order_Item VALUES (v_oid, p2, q2); UPDATE Product SET stock = stock - q2 WHERE product_id = p2; COMMIT; SELECT CONCAT('SUCCESS: order ', v_oid, ' placed') AS status; END;

-- 11a. SUCCESS test: customer 5 buys 2 mice and 1 keyboard
CALL place_order(5, 2, 2, 3, 1);

-- 11b. FAILURE test: customer 5 asks for 10 webcams (only 5 in stock) -> full ROLLBACK
CALL place_order(5, 6, 10, 2, 1);

-- 11c. Verify stock and orders after both tests
SELECT product_id, product_name, stock FROM Product;
SELECT * FROM Order_Item ORDER BY order_id;

-- 12. Manual ROLLBACK demo (no procedure needed)
START TRANSACTION; UPDATE Product SET stock = stock - 1 WHERE product_id = 1; SELECT product_name, stock FROM Product WHERE product_id = 1; ROLLBACK; SELECT product_name, stock FROM Product WHERE product_id = 1;
