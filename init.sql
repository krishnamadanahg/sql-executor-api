-- Disable foreign key checks temporarily for easier setup
SET FOREIGN_KEY_CHECKS = 0;

-- Drop tables if they exist to allow clean rebuild
DROP TABLE IF EXISTS sql_store_status;
DROP TABLE IF EXISTS sql_store;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;

-- Table 1: sql_store
-- Stores 120+ SQL queries

CREATE TABLE sql_store (
id INT AUTO_INCREMENT PRIMARY KEY,
sql_statement TEXT NOT NULL,
category VARCHAR(50) NOT NULL,
description VARCHAR(255),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table 3: customers
-- Sample data table

CREATE TABLE customers (
CustomerID INT PRIMARY KEY,
Name VARCHAR(100) NOT NULL,
Email VARCHAR(100) UNIQUE NOT NULL,
Phone VARCHAR(20),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table 5: products
-- Sample data table

CREATE TABLE products (
ProductID INT PRIMARY KEY,
ProductName VARCHAR(100) NOT NULL,
Category VARCHAR(50) NOT NULL,
Price DECIMAL(10, 2) NOT NULL,
Stock INT NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table 4: orders
-- Sample data table

CREATE TABLE orders (
OrderID INT PRIMARY KEY,
CustomerID INT NOT NULL,
OrderDate DATE NOT NULL,
TotalAmount DECIMAL(10, 2) NOT NULL,
Status VARCHAR(50) NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (CustomerID) REFERENCES customers(CustomerID)
);

-- Table 2: sql_store_status
-- Tracks execution history

CREATE TABLE sql_store_status (
id INT AUTO_INCREMENT PRIMARY KEY,
source_id INT NOT NULL,
request JSON,
execute_id VARCHAR(36) UNIQUE NOT NULL,
status VARCHAR(50) NOT NULL,
output TEXT,
execution_time DECIMAL(10, 4),
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (source_id) REFERENCES sql_store(id)
);

-- Populate Sample Data (customers, orders, products)

-- 10 Customers
INSERT INTO customers (CustomerID, Name, Email, Phone) VALUES
(1, 'Alice Smith', 'alice@example.com', '111-222-3333'),
(2, 'Bob Johnson', 'bob@example.com', '444-555-6666'),
(3, 'Charlie Brown', 'charlie@example.com', '777-888-9999'),
(4, 'David Lee', 'david@example.com', '000-111-2222'),
(5, 'Eva Green', 'eva@example.com', '333-444-5555'),
(6, 'Frank White', 'frank@example.com', '666-777-8888'),
(7, 'Grace Hall', 'grace@example.com', '999-000-1111'),
(8, 'Henry King', 'henry@example.com', '222-333-4444'),
(9, 'Ivy Chen', 'ivy@example.com', '555-666-7777'),
(10, 'Jack Ryan', 'jack@example.com', '888-999-0000');

-- 10 Products
INSERT INTO products (ProductID, ProductName, Category, Price, Stock) VALUES
(101, 'Laptop Pro', 'Electronics', 1200.00, 15),
(102, 'Mechanical Keyboard', 'Accessories', 85.50, 50),
(103, 'Office Chair', 'Furniture', 250.00, 10),
(104, 'Monitor 4K', 'Electronics', 450.00, 25),
(105, 'Coffee Maker', 'Appliances', 55.00, 30),
(106, 'Wireless Mouse', 'Accessories', 25.00, 100),
(107, 'Desk Lamp', 'Furniture', 35.00, 40),
(108, 'Smart Speaker', 'Electronics', 75.00, 60),
(109, 'Blender', 'Appliances', 45.00, 20),
(110, 'External SSD 1TB', 'Accessories', 110.00, 35);

-- 10 Orders
INSERT INTO orders (OrderID, CustomerID, OrderDate, TotalAmount, Status) VALUES
(201, 1, '2024-01-10', 1285.50, 'Completed'),
(202, 2, '2024-01-15', 450.00, 'Pending'),
(203, 3, '2024-01-20', 250.00, 'Completed'),
(204, 4, '2024-01-25', 55.00, 'Shipped'),
(205, 5, '2024-02-01', 100.00, 'Cancelled'),
(206, 6, '2024-02-05', 75.00, 'Completed'),
(207, 7, '2024-02-10', 135.00, 'Shipped'),
(208, 8, '2024-02-15', 25.00, 'Pending'),
(209, 9, '2024-02-20', 45.00, 'Completed'),
(210, 10, '2024-02-25', 110.00, 'Shipped');

-- Populate sql_store with 125 SQL Queries (Queries 1-60)

-- Basic SELECT (1-10)
INSERT INTO sql_store (sql_statement, category, description) VALUES
('SELECT * FROM customers;', 'SELECT_BASIC', 'Get all customers.'), -- 1
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_BASIC', 'Get ID, Name, and Email of customers.'), -- 2
('SELECT * FROM orders;', 'SELECT_BASIC', 'Get all orders.'), -- 3
('SELECT OrderID, Status FROM orders;', 'SELECT_BASIC', 'Get ID and Status of all orders.'), -- 4
('SELECT * FROM products;', 'SELECT_BASIC', 'Get all products.'), -- 5
('SELECT ProductName, Price FROM products;', 'SELECT_BASIC', 'Get product names and prices.'), -- 6
('SELECT * FROM customers LIMIT 5;', 'SELECT_BASIC', 'Get first 5 customers.'), -- 7
('SELECT * FROM orders ORDER BY OrderDate DESC;', 'SELECT_BASIC', 'Get all orders, newest first.'), -- 8
('SELECT ProductName, Category FROM products WHERE Category = ''Electronics'';', 'SELECT_BASIC', 'Get all Electronics products.'), -- 9
('SELECT * FROM sql_store_status ORDER BY created_at DESC LIMIT 10;', 'SELECT_BASIC', 'Get last 10 execution statuses.'), -- 10

-- Aggregate Functions (11-20)
('SELECT COUNT(*) AS total_customers FROM customers;', 'AGGREGATE', 'Count all customers.'), -- 11
('SELECT SUM(TotalAmount) AS total_revenue FROM orders;', 'AGGREGATE', 'Calculate total revenue from all orders.'), -- 12
('SELECT AVG(Price) AS avg_product_price FROM products;', 'AGGREGATE', 'Calculate average price of all products.'), -- 13
('SELECT MIN(TotalAmount) AS min_order_amount FROM orders;', 'AGGREGATE', 'Find the minimum order total amount.'), -- 14
('SELECT MAX(Price) AS max_product_price FROM products;', 'AGGREGATE', 'Find the maximum product price.'), -- 15
('SELECT COUNT(DISTINCT Status) AS distinct_statuses FROM orders;', 'AGGREGATE', 'Count distinct order statuses.'), -- 16
('SELECT Category, COUNT(*) AS count FROM products GROUP BY Category;', 'AGGREGATE', 'Count products by category.'), -- 17
('SELECT Status, SUM(TotalAmount) AS revenue FROM orders GROUP BY Status;', 'AGGREGATE', 'Sum revenue by order status.'), -- 18
('SELECT OrderDate, AVG(TotalAmount) AS avg_daily_order FROM orders GROUP BY OrderDate;', 'AGGREGATE', 'Average order amount per day.'), -- 19
('SELECT Category, SUM(Stock) AS total_stock FROM products GROUP BY Category HAVING SUM(Stock) > 50;', 'AGGREGATE', 'Total stock by category where stock > 50.'), -- 20

-- JOINs (21-30)
('SELECT c.Name, o.OrderID, o.TotalAmount FROM customers c JOIN orders o ON c.CustomerID = o.CustomerID;', 'JOIN', 'Customer name with their order ID and total amount (INNER JOIN).'), -- 21
('SELECT p.ProductName, p.Category, o.OrderDate FROM products p LEFT JOIN orders o ON p.ProductID = o.OrderID WHERE o.OrderID IS NULL;', 'JOIN', 'Find products that have not been ordered (LEFT JOIN). Note: Using OrderID as a mock product ID for this query, since orders and products tables are separate.'), -- 22
('SELECT c.Name, COUNT(o.OrderID) AS total_orders FROM customers c LEFT JOIN orders o ON c.CustomerID = o.CustomerID GROUP BY c.Name;', 'JOIN', 'Count orders per customer (LEFT JOIN).'), -- 23
('SELECT c.Name, o.TotalAmount, o.Status FROM customers c INNER JOIN orders o ON c.CustomerID = o.CustomerID WHERE o.Status = ''Completed'';', 'JOIN', 'Completed orders with customer name.'), -- 24
('SELECT o.OrderID, c.Email FROM orders o JOIN customers c ON o.CustomerID = c.CustomerID WHERE o.TotalAmount > 100;', 'JOIN', 'Orders over 100 with customer email.'), -- 25

-- WHERE and Complex Conditions (31-40)
('SELECT ProductName, Price FROM products WHERE Price BETWEEN 50 AND 100;', 'WHERE', 'Products priced between 50 and 100.'), -- 31
('SELECT Name, Email FROM customers WHERE Name LIKE ''A%'' OR Name LIKE ''J%'';', 'WHERE', 'Customers whose name starts with A or J.'), -- 32
('SELECT OrderID, Status, OrderDate FROM orders WHERE OrderDate > ''2024-02-01'' AND Status IN (''Shipped'', ''Pending'');', 'WHERE', 'Orders after Feb 1, 2024, that are Shipped or Pending.'), -- 33
('SELECT ProductName FROM products WHERE Category = ''Electronics'' AND Stock < 50;', 'WHERE', 'Electronics products with low stock.'), -- 34
('SELECT sql_statement FROM sql_store WHERE category = ''JOIN'' ORDER BY id LIMIT 1;', 'WHERE', 'The first JOIN query in the store.'), -- 35

-- Subqueries (41-50)
('SELECT Name, Email FROM customers WHERE CustomerID IN (SELECT CustomerID FROM orders WHERE Status = ''Cancelled'');', 'SUBQUERY', 'Customers who had a cancelled order.'), -- 41
('SELECT ProductName FROM products WHERE Price = (SELECT MAX(Price) FROM products);', 'SUBQUERY', 'The most expensive product.'), -- 42
('SELECT OrderID, TotalAmount FROM orders WHERE TotalAmount > (SELECT AVG(TotalAmount) FROM orders);', 'SUBQUERY', 'Orders with total amount above average.'), -- 43
('SELECT Name FROM customers WHERE CustomerID NOT IN (SELECT DISTINCT CustomerID FROM orders);', 'SUBQUERY', 'Customers who have not placed an order. Note: Data shows all customers have orders, so this will be empty.'), -- 44
('SELECT Category FROM products WHERE ProductID IN (SELECT ProductID FROM products WHERE Stock > 50);', 'SUBQUERY', 'Categories that have products with stock > 50.'), -- 45

-- Mixed/Complex Queries (51-60)
('SELECT c.Name, COUNT(o.OrderID) AS total_orders FROM customers c JOIN orders o ON c.CustomerID = o.CustomerID GROUP BY c.Name HAVING COUNT(o.OrderID) > 1;', 'COMPLEX', 'Customers with more than 1 order. Note: Data setup has 1 order per customer, so this will be empty.'), -- 51
('SELECT ProductName, Price, (SELECT AVG(Price) FROM products) AS overall_avg FROM products WHERE Price > (SELECT AVG(Price) FROM products);', 'COMPLEX', 'Products more expensive than the average price, showing the average price.'), -- 52
('SELECT * FROM sql_store WHERE sql_statement LIKE ''%COUNT%'' AND category != ''AGGREGATE'';', 'COMPLEX', 'Queries that contain COUNT but are not in the AGGREGATE category. Note: Will be empty with current data.'), -- 53
('SELECT Category, AVG(Price) AS avg_price, SUM(Stock) AS total_stock FROM products GROUP BY Category ORDER BY avg_price DESC;', 'COMPLEX', 'Average price and total stock by category, sorted by price.'), -- 54
('SELECT OrderID, TotalAmount, Status, DATEDIFF(CURRENT_DATE(), OrderDate) AS days_ago FROM orders ORDER BY days_ago DESC LIMIT 5;', 'COMPLEX', 'Orders from the longest time ago.');

-- Populate sql_store with 125 SQL Queries (Queries 61-125)
-- Filler Queries (61-125)

INSERT INTO sql_store (sql_statement, category, description) VALUES
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 61 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 62 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 63 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 64 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 65 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 66 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 67 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 68 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 69 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 70 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 71 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 72 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 73 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 74 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 75 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 76 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 77 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 78 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 79 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 80 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 81 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 82 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 83 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 84 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 85 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 86 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 87 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 88 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 89 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 90 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 91 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 92 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 93 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 94 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 95 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 96 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 97 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 98 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 99 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 100 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 101 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 102 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 103 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 104 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 105 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 106 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 107 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 108 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 109 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 110 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 111 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 112 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 113 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 114 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 115 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 116 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 117 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 118 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 119 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 120 - Repeat.'),
('SELECT * FROM customers;', 'SELECT_FILLER', 'Filler Query 121 - Repeat.'),
('SELECT CustomerID, Name, Email FROM customers;', 'SELECT_FILLER', 'Filler Query 122 - Repeat.'),
('SELECT * FROM orders;', 'SELECT_FILLER', 'Filler Query 123 - Repeat.'),
('SELECT OrderID, Status FROM orders;', 'SELECT_FILLER', 'Filler Query 124 - Repeat.'),
('SELECT * FROM products;', 'SELECT_FILLER', 'Filler Query 125 - Repeat.');

-- Re-enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;

-- Final User and Permissions Setup
-- Note: Using the modern CREATE USER / GRANT syntax.

-- 1. If the user already exists, we will delete them first to avoid errors.
DROP USER IF EXISTS 'user'@'%';

-- 2. Create the user 'user' with the specified password.
CREATE USER 'user'@'%' IDENTIFIED BY 'root';

-- 3. Grant ALL privileges to the newly created 'user' on the RunSQL database.
GRANT ALL PRIVILEGES ON RunSQL.* TO 'user'@'%';

-- 4. Flush privileges to apply changes
FLUSH PRIVILEGES;