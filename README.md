# Online-Store-Orders-A-Relational-Database-Mini-Project
A beginner-friendly relational database project for an online store where customers place orders containing several products. It demonstrates table design, normalisation (up to 3NF), multi-table joins, aggregate queries and transaction control with ROLLBACK.

📌 Problem Statement

Customers place orders that contain several products. The system should:

Store customers and products.
Record each order and the products (with quantities) inside it.
Calculate the total of every order.
Reduce stock when an order is placed, and roll back the whole order if any item is out of stock.
🧩 Concepts Covered
Concept	Where it is used
Order total	SUM(qty × price) for every order
Four-table join	Customer → Orders → Order_Item → Product
Normalisation	Orders(product1, product2, …) becomes Order_Item rows (1NF, 2NF, 3NF)
Transaction	Placing an order reduces stock; ROLLBACK if any item is out of stock
Constraints	PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL, CHECK, DEFAULT
🗂️ Database Schema
Customer (customer_id PK, name, email UNIQUE, phone, city)
Product  (product_id PK, product_name, price, stock)
Orders   (order_id PK, customer_id FK → Customer, order_date)
Order_Item (order_id FK → Orders, product_id FK → Product, qty, PK(order_id, product_id))

🔄 Normalisation Summary
Form	What was done
UNF	Orders(order_id, customer_name, order_date, product1, qty1, product2, qty2, …) – repeating groups
1NF	Repeating product columns replaced by one row per product in Order_Item
2NF	product_name and price depend only on product_id, so they moved to Product
3NF	Customer details depend on customer_id (not order_id), so they moved to Customer
🚀 Getting Started
Prerequisites
MySQL 8.0.16 or later (needed so CHECK constraints are enforced)
MySQL Workbench, DBeaver, or the mysql command line
Run the project
bash
git clone https://github.com/<your-username>/online-store-orders.git
cd online-store-orders
mysql -u root -p < online_store_orders.sql

Or open online_store_orders.sql in MySQL Workbench and run it statement by statement. Every statement is written on a single line so it can be copy-pasted easily.

Note: If you use the mysql command line, the stored procedure needs DELIMITER // before it and DELIMITER ; after it. MySQL Workbench and phpMyAdmin do not need this.

🔍 Key Queries

Order total = SUM(qty × price)

sql
SELECT o.order_id, SUM(oi.qty * p.price) AS order_total FROM Orders o JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id GROUP BY o.order_id;

Four-table join

sql
SELECT c.name, o.order_id, o.order_date, p.product_name, oi.qty, p.price, (oi.qty * p.price) AS line_total FROM Customer c JOIN Orders o ON c.customer_id = o.customer_id JOIN Order_Item oi ON o.order_id = oi.order_id JOIN Product p ON oi.product_id = p.product_id ORDER BY o.order_id;

Place an order (stock reduction with ROLLBACK)

sql
CALL place_order(5, 2, 2, 3, 1);   -- success: 2 mice + 1 keyboard for customer 5
CALL place_order(5, 6, 10, 2, 1);  -- fails: only 5 webcams in stock -> ROLLBACK

The full set of queries (spending per customer, customers with no orders, best-selling products, low-stock items) is in online_store_orders.sql.

📊 Sample Output
order_id	order_total (INR)
1	56,400
2	3,250
3	2,700
4	8,900
5	2,800
🔁 How the Transaction Works
START TRANSACTION
Insert the order into Orders
Insert each item into Order_Item
Reduce Product.stock for each item
If any stock would drop below 0, the CHECK (stock >= 0) constraint raises an error, the handler runs ROLLBACK, and nothing is saved
Otherwise COMMIT



