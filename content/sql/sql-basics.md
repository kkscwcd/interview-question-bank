---
title: SQL Basics & Theory
order: 1
---

## What are DDL, DML, DCL and TCL commands?

SQL statements fall into four groups:

| Group | Meaning | Commands |
|---|---|---|
| **DDL** | Data Definition Language: defines structure | `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME` |
| **DML** | Data Manipulation Language: works with rows | `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| **DCL** | Data Control Language: permissions | `GRANT`, `REVOKE` |
| **TCL** | Transaction Control Language | `COMMIT`, `ROLLBACK`, `SAVEPOINT`, `SET TRANSACTION` |

Some books put `SELECT` in its own group, **DQL** (Data Query Language). Note that `TRUNCATE` counts as DDL even though it removes rows. In Oracle and MySQL, DDL statements **commit implicitly**, so they cannot be rolled back. PostgreSQL and SQL Server allow most DDL inside a transaction.

## What is the difference between a primary key and a unique key?

| | Primary key | Unique key |
|---|---|---|
| Purpose | Identifies each row | Stops duplicate values in a column |
| How many per table | One | Many |
| NULLs | Not allowed | Allowed (PostgreSQL, MySQL and Oracle allow many NULLs; SQL Server allows only one) |
| Index | Creates a unique index (clustered by default in SQL Server and InnoDB) | Creates a unique non-clustered index |
| Referenced by foreign keys | Usually | Also possible |

```sql
CREATE TABLE app_user (
  id    INT PRIMARY KEY,
  email VARCHAR(100) UNIQUE,
  phone VARCHAR(20)  UNIQUE
);
```

## What is a foreign key, and what does ON DELETE CASCADE do?

A **foreign key** is a column (or set of columns) whose values must match a primary or unique key in another table, or be NULL. It enforces **referential integrity**: you cannot insert an order for a customer that does not exist.

```sql
CREATE TABLE orders (
  id          INT PRIMARY KEY,
  customer_id INT NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customer(id)
    ON DELETE CASCADE
    ON UPDATE NO ACTION
);
```

What happens to child rows when the parent row is deleted:

| Option | Effect |
|---|---|
| `NO ACTION` / `RESTRICT` (default) | The delete fails while child rows exist |
| `CASCADE` | Child rows are deleted too |
| `SET NULL` | Child foreign key is set to NULL |
| `SET DEFAULT` | Child foreign key is set to its default value |

Use `CASCADE` for true "part of" data such as order lines. Be careful with it on important data: one delete can silently remove thousands of rows. Also index foreign key columns. Most databases do not do it for you (MySQL InnoDB does), and without an index each parent delete scans the child table.

## Define candidate, composite, alternate and surrogate keys with an example.

Take `employee(emp_id, email, national_id, name)`:

- **Super key**: any set of columns that uniquely identifies a row, for example `(emp_id, name)`.
- **Candidate key**: a minimal super key. Here `emp_id`, `email` and `national_id` are all candidates.
- **Primary key**: the candidate key you choose, for example `emp_id`.
- **Alternate key**: a candidate key not chosen as primary (`email`, `national_id`). Enforce it with a `UNIQUE` constraint.
- **Composite key**: a key made of two or more columns, for example `(order_id, product_id)` in an `order_item` table.
- **Natural key**: a key with business meaning, such as `email` or an ISBN.
- **Surrogate key**: an artificial key with no business meaning, usually an auto-generated number or UUID. It never changes, so foreign keys stay stable even if an email changes.

## What constraints can you define on a table?

| Constraint | What it enforces |
|---|---|
| `NOT NULL` | Column must have a value |
| `UNIQUE` | No duplicate values |
| `PRIMARY KEY` | `UNIQUE` plus `NOT NULL`, one per table |
| `FOREIGN KEY` | Value must exist in the referenced table |
| `CHECK` | A condition each row must meet |
| `DEFAULT` | Value used when the insert does not give one |

```sql
CREATE TABLE product (
  id       INT PRIMARY KEY,
  sku      VARCHAR(20) NOT NULL UNIQUE,
  price    DECIMAL(10,2) NOT NULL CHECK (price >= 0),
  status   VARCHAR(10) DEFAULT 'ACTIVE',
  category_id INT REFERENCES category(id)
);
```

Constraints keep bad data out no matter which application writes to the table. MySQL only enforces `CHECK` from version 8.0.16; older versions parse it and ignore it.

## What is the difference between CHAR and VARCHAR?

| | `CHAR(n)` | `VARCHAR(n)` |
|---|---|---|
| Length | Fixed: always stores `n` characters, padded with spaces | Variable: stores only the actual characters plus 1 to 2 bytes of length |
| Best for | Values of a known, fixed length: country codes, `Y`/`N` flags | Names, emails, addresses |
| Trailing spaces | Padding is added on store and usually ignored on compare | Kept as entered |

- `NCHAR` / `NVARCHAR` (SQL Server) store Unicode. PostgreSQL and MySQL with `utf8mb4` store Unicode in normal `VARCHAR`.
- Oracle calls it `VARCHAR2`.
- `TEXT` / `CLOB` hold very long strings but have limits on indexing and defaults.

Rule of thumb: use `VARCHAR` unless the length is truly fixed.

## Which functions help you handle NULL values?

`NULL` means "unknown or missing". You test it with `IS NULL` / `IS NOT NULL`, never with `= NULL`.

| Function | What it does |
|---|---|
| `COALESCE(a, b, c)` | Returns the first non-NULL argument (ANSI, works everywhere) |
| `NULLIF(a, b)` | Returns NULL if `a = b`, otherwise `a`. Handy to avoid divide by zero |
| `IFNULL(a, b)` | MySQL: two-argument COALESCE |
| `ISNULL(a, b)` | SQL Server: two-argument COALESCE |
| `NVL(a, b)` | Oracle: two-argument COALESCE |

```sql
SELECT name,
       COALESCE(phone, email, 'no contact')      AS contact,
       salary + COALESCE(bonus, 0)               AS total_pay,   -- salary + NULL would be NULL
       commission / NULLIF(deals_closed, 0)      AS commission_per_deal
FROM sales_rep;
```

Remember: any arithmetic or string concatenation with NULL gives NULL (except Oracle, which treats `''` as NULL and ignores NULL in `||`), and aggregates such as `SUM` and `AVG` skip NULLs.

## What is a view, and can you update data through it?

A **view** is a saved `SELECT` with a name. It stores no data; each query on the view runs the underlying query.

```sql
CREATE VIEW high_earners AS
SELECT id, name, salary, dept_id
FROM employee
WHERE salary > 100000;

SELECT * FROM high_earners WHERE dept_id = 1;
```

Why use views:

- **Simplify** complex joins for report writers.
- **Security**: grant access to the view but not to the base table, hiding columns such as salary.
- **Stable interface**: the table can change while the view keeps the old shape.

A **simple view** (one table, no `GROUP BY`, `DISTINCT`, aggregates or `UNION`) is usually **updatable**: an `INSERT`, `UPDATE` or `DELETE` on it changes the base table. Add `WITH CHECK OPTION` to stop changes that would make a row fall outside the view's `WHERE`. Complex views need `INSTEAD OF` triggers to be updatable.

## What is a materialized view, and how is it different from a normal view?

A **materialized view** stores the result of its query physically, like a table, so reads are fast. The cost is that the data goes **stale** until it is refreshed.

| | View | Materialized view |
|---|---|---|
| Stores data | No | Yes |
| Read speed | Same as running the query | Fast, can be indexed |
| Freshness | Always current | As of the last refresh |
| Typical use | Simplify or secure queries | Expensive reports, dashboards, aggregates |

```sql
-- PostgreSQL
CREATE MATERIALIZED VIEW dept_salary_summary AS
SELECT dept_id, COUNT(*) AS headcount, AVG(salary) AS avg_salary
FROM employee
GROUP BY dept_id;

REFRESH MATERIALIZED VIEW CONCURRENTLY dept_salary_summary;  -- needs a unique index
```

Oracle supports scheduled and fast (incremental) refresh. SQL Server has **indexed views**, which stay up to date automatically. MySQL has no materialized views; people use a summary table filled by a scheduled job.

## What is the difference between a stored procedure and a function?

| | Stored procedure | Function |
|---|---|---|
| Returns | Zero or more values through OUT parameters or result sets | Exactly one value (scalar) or a table |
| Called from | `CALL` / `EXEC` | Inside a SQL statement: `SELECT`, `WHERE` |
| Data changes | Can run `INSERT`/`UPDATE`/`DELETE` | Usually not allowed (SQL Server, Oracle in queries) |
| Transactions | Can `COMMIT` / `ROLLBACK` (in most databases) | No |
| Typical use | A business process: "close month end" | A calculation: "tax for an amount" |

```sql
-- MySQL style
CREATE FUNCTION annual_salary(monthly DECIMAL(10,2)) RETURNS DECIMAL(12,2)
DETERMINISTIC
RETURN monthly * 12;

SELECT name, annual_salary(salary) FROM employee;
```

Benefits of both: logic runs close to the data, fewer network round trips, and permissions can be granted on the routine instead of the tables. The downside is business logic that is harder to version, test and scale than application code.

## What is a trigger, and when should you avoid it?

A **trigger** is code the database runs automatically **before**, **after** or **instead of** an `INSERT`, `UPDATE` or `DELETE` on a table.

```sql
-- PostgreSQL: keep an audit trail of salary changes
CREATE FUNCTION log_salary_change() RETURNS trigger AS $$
BEGIN
  INSERT INTO salary_audit(emp_id, old_salary, new_salary, changed_at)
  VALUES (OLD.id, OLD.salary, NEW.salary, now());
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_salary_audit
AFTER UPDATE OF salary ON employee
FOR EACH ROW EXECUTE FUNCTION log_salary_change();
```

Good uses: audit logs, keeping `updated_at` current, enforcing rules that constraints cannot express.

Avoid them for core business logic: they are **hidden** (developers forget they exist), they slow down every write, they make bulk loads slow, and chains of triggers firing other triggers are hard to debug.

## What is a cursor, and why should you usually avoid it?

A **cursor** lets procedural code walk through a result set **one row at a time**: declare, open, fetch in a loop, close.

```sql
-- SQL Server: row-by-row raise (the slow way)
DECLARE @id INT;
DECLARE emp_cur CURSOR FOR SELECT id FROM employee WHERE dept_id = 2;
OPEN emp_cur;
FETCH NEXT FROM emp_cur INTO @id;
WHILE @@FETCH_STATUS = 0
BEGIN
  UPDATE employee SET salary = salary * 1.10 WHERE id = @id;
  FETCH NEXT FROM emp_cur INTO @id;
END;
CLOSE emp_cur;
DEALLOCATE emp_cur;

-- The set-based way: one statement, much faster
UPDATE employee SET salary = salary * 1.10 WHERE dept_id = 2;
```

Why avoid them: SQL engines are built for **set-based** work. A cursor does one round of work per row, holds locks and memory longer, and is often 10 to 100 times slower. Use them only when each row really needs separate procedural steps, such as calling an external procedure per row, and even then consider batching.

## How do auto increment, identity columns and sequences generate keys?

| Database | Syntax |
|---|---|
| MySQL | `id INT AUTO_INCREMENT PRIMARY KEY` |
| PostgreSQL | `id INT GENERATED ALWAYS AS IDENTITY` (older: `SERIAL`) |
| SQL Server | `id INT IDENTITY(1,1) PRIMARY KEY` |
| Oracle 12c+ | `id NUMBER GENERATED ALWAYS AS IDENTITY` |

A **sequence** is a standalone object that hands out numbers. Several tables can share it, and you can get a value before inserting:

```sql
CREATE SEQUENCE order_seq START WITH 1000 INCREMENT BY 1;

SELECT nextval('order_seq');          -- PostgreSQL
SELECT order_seq.NEXTVAL FROM dual;   -- Oracle
SELECT NEXT VALUE FOR order_seq;      -- SQL Server
```

Key point: generated values can have **gaps**. Rolled-back inserts, cached sequence values and server restarts all skip numbers. Never rely on IDs being consecutive, for example to count rows or build invoice numbers that must have no gaps.

## What does ACID stand for?

- **Atomicity**: a transaction is all or nothing. If one step fails, every change is rolled back.
- **Consistency**: a transaction moves the database from one valid state to another, keeping all constraints.
- **Isolation**: concurrent transactions do not see each other's unfinished work (how strictly depends on the isolation level).
- **Durability**: once committed, changes survive a crash, because they are written to the log on disk.

## How do COMMIT, ROLLBACK and SAVEPOINT work?

- `BEGIN` / `START TRANSACTION` opens a transaction (many tools run in auto-commit mode until you do).
- `COMMIT` makes all changes since the start permanent and visible to others.
- `ROLLBACK` undoes all changes since the start.
- `SAVEPOINT name` marks a point inside the transaction. `ROLLBACK TO SAVEPOINT name` undoes only the work after that point; the transaction stays open.

```sql
START TRANSACTION;
INSERT INTO orders (id, customer_id, amount) VALUES (201, 1, 500);
SAVEPOINT after_order;
INSERT INTO order_item (order_id, product_id, qty) VALUES (201, 99, 1);  -- fails: bad product
ROLLBACK TO SAVEPOINT after_order;   -- order row is kept
INSERT INTO order_item (order_id, product_id, qty) VALUES (201, 7, 1);
COMMIT;                              -- order and the good item are saved
```

SQL Server uses `SAVE TRANSACTION name` and `ROLLBACK TRANSACTION name`.

## What is an index, and what does it cost?

An **index** is a separate sorted structure (usually a B-tree) that maps column values to row locations, like the index at the back of a book. It lets the database find rows without scanning the whole table.

```sql
CREATE INDEX idx_employee_email ON employee(email);
```

It speeds up `WHERE`, `JOIN`, `ORDER BY` and `GROUP BY` on the indexed columns. The costs:

- **Slower writes**: every `INSERT`, `DELETE` and every `UPDATE` of an indexed column must also update each index.
- **Storage**: each index takes disk and memory (buffer cache).
- **Maintenance**: indexes fragment or bloat and need rebuilding or vacuuming.
- **Planning**: too many similar indexes confuse the optimizer and waste space.

Index columns that are used often in filters and joins and have many distinct values. Do not index everything.

## What is the difference between a clustered and a non-clustered index?

| | Clustered index | Non-clustered index |
|---|---|---|
| What it stores | The table rows themselves, in key order | Key values plus a pointer to the row |
| How many per table | One (rows can be sorted only one way) | Many |
| Lookup | Finding the key finds the row | Finds the key, then follows the pointer (a "key lookup" or "bookmark lookup") |
| Good for | Range scans on the key, e.g. `BETWEEN` dates | Selective lookups on other columns |

Database details:

- **SQL Server**: the primary key is clustered by default; you can choose another column.
- **MySQL InnoDB**: the primary key **is** the clustered index. Secondary indexes store the primary key value, so a long primary key makes every index bigger.
- **PostgreSQL**: tables are heaps; every index is non-clustered. `CLUSTER` reorders the table once but does not keep it ordered.
- **Oracle**: heap tables by default; an **index-organized table** is the clustered equivalent.

## How does the CASE expression work?

`CASE` returns a value based on conditions, like if/else inside a query. It can be used in `SELECT`, `WHERE`, `ORDER BY`, `GROUP BY` and `UPDATE`.

```sql
-- Searched CASE: any condition
SELECT name, salary,
       CASE
         WHEN salary >= 120000 THEN 'High'
         WHEN salary >= 90000  THEN 'Medium'
         ELSE 'Low'
       END AS band
FROM employee;

-- Simple CASE: compare one expression to values
SELECT name,
       CASE dept_id WHEN 1 THEN 'Engineering' WHEN 2 THEN 'Sales' ELSE 'Other' END AS dept
FROM employee;

-- Custom sort order
SELECT * FROM ticket
ORDER BY CASE priority WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END;
```

Conditions are checked top to bottom and the first match wins. Without an `ELSE`, unmatched rows get NULL. Simple `CASE` cannot match NULL, because `NULL = NULL` is not true; use `WHEN col IS NULL` in a searched `CASE`.

## What is the difference between SQL and NoSQL databases?

| | SQL (relational) | NoSQL |
|---|---|---|
| Data model | Tables with fixed schema, rows and columns | Document, key-value, wide-column or graph |
| Schema | Defined up front, changed with migrations | Flexible, often per record |
| Relationships | Joins and foreign keys | Usually embedded or denormalized data |
| Transactions | Full ACID across tables | Varies: often per document, some support multi-document ACID |
| Scaling | Mostly vertical, plus read replicas; sharding is harder | Built for horizontal scaling across nodes |
| Examples | PostgreSQL, MySQL, Oracle, SQL Server | MongoDB, Redis, Cassandra, DynamoDB, Neo4j |

Choose SQL for structured data with relationships and strong consistency needs (orders, payments, accounting). Choose NoSQL for huge write volumes, flexible or nested data, caching, or simple access patterns at massive scale. Many systems use both.

## What is the difference between OLTP and OLAP?

| | OLTP (online transaction processing) | OLAP (online analytical processing) |
|---|---|---|
| Purpose | Run the business: place order, update account | Analyse the business: trends, reports |
| Queries | Many short reads and writes touching few rows | Few large read-only queries scanning millions of rows |
| Schema | Normalized (3NF) | Denormalized: star or snowflake schema, fact and dimension tables |
| Data | Current | Historical, loaded by ETL/ELT |
| Storage | Row-oriented | Often column-oriented |
| Examples | PostgreSQL, MySQL, Oracle for an app | Snowflake, BigQuery, Redshift, ClickHouse |

## Explain 1NF, 2NF, 3NF and BCNF with a small example.

Start with one wide table:

`order_data(order_id, order_date, customer_id, customer_city, products)` where `products` holds `'Pen, Book'`.

**1NF: atomic values, no repeating groups.** Each cell holds one value. Split the list into one row per product:

`order_line(order_id, product_id, order_date, customer_id, customer_city, product_name, qty)` with key `(order_id, product_id)`.

**2NF: 1NF and no partial dependency.** No column may depend on only part of a composite key. `product_name` depends only on `product_id`; `order_date` and `customer_id` depend only on `order_id`. Split:

- `orders(order_id, order_date, customer_id, customer_city)`
- `product(product_id, product_name)`
- `order_line(order_id, product_id, qty)`

**3NF: 2NF and no transitive dependency.** Non-key columns must depend only on the key. In `orders`, `customer_city` depends on `customer_id`, not on `order_id`. Move it:

- `orders(order_id, order_date, customer_id)`
- `customer(customer_id, customer_city)`

**BCNF: every determinant is a candidate key.** A stricter 3NF. Example: `enrolment(student, course, teacher)` where each teacher teaches only one course. The key is `(student, course)`, but `teacher -> course` and `teacher` is not a key. Split into `(student, teacher)` and `(teacher, course)`.

A short way to remember 1NF to 3NF: every non-key column depends on "the key, the whole key, and nothing but the key".

## What is the difference between a correlated and a non-correlated subquery?

A **non-correlated** subquery does not refer to the outer query. It can run once on its own, and its result is reused:

```sql
-- Employees earning more than the company average
SELECT name, salary
FROM employee
WHERE salary > (SELECT AVG(salary) FROM employee);
```

A **correlated** subquery refers to a column of the outer query, so logically it runs **once per outer row**:

```sql
-- Employees earning more than their own department's average
SELECT e.name, e.salary
FROM employee e
WHERE e.salary > (SELECT AVG(x.salary)
                  FROM employee x
                  WHERE x.dept_id = e.dept_id);   -- refers to the outer row
```

Correlated subqueries can be slow on large tables, although modern optimizers often rewrite them as joins. Alternatives are a join to a grouped derived table or a window function (`AVG(salary) OVER (PARTITION BY dept_id)`).

## What is the difference between RANK, DENSE_RANK and ROW_NUMBER?

All three number rows in a window ordered by some column. They differ only on **ties**:

| salary | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` |
|---|---|---|---|
| 150000 | 1 | 1 | 1 |
| 120000 | 2 | 2 | 2 |
| 120000 | 3 | 2 | 2 |
| 115000 | 4 | 4 | 3 |

- **ROW_NUMBER**: always unique, ties broken arbitrarily (add a tie-breaker column to make it stable).
- **RANK**: ties share a rank, then it **skips** numbers (1, 2, 2, 4), like a sports ranking.
- **DENSE_RANK**: ties share a rank with **no gaps** (1, 2, 2, 3).

```sql
SELECT name, salary,
       ROW_NUMBER() OVER (ORDER BY salary DESC) AS rn,
       RANK()       OVER (ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS drnk
FROM employee;
```

Use `DENSE_RANK` for "Nth highest salary", `ROW_NUMBER` to pick exactly one row per group (removing duplicates), and `RANK` for competition-style rankings.

## How do the LIKE wildcards work?

| Pattern | Matches |
|---|---|
| `%` | Any sequence of zero or more characters |
| `_` | Exactly one character |
| `'A%'` | Starts with A |
| `'%son'` | Ends with "son" |
| `'%an%'` | Contains "an" |
| `'_a%'` | Second letter is "a" |
| `'____'` | Exactly four characters |

```sql
SELECT name FROM employee WHERE email LIKE '%@corp.com';

-- Search for a literal % or _ with ESCAPE
SELECT code FROM promo WHERE code LIKE '50!%%' ESCAPE '!';   -- starts with "50%"
```

Points interviewers check:

- **Case sensitivity** depends on the database and collation: MySQL and SQL Server are usually case-insensitive, PostgreSQL and Oracle are case-sensitive (PostgreSQL has `ILIKE`).
- A **leading wildcard** (`'%son'`) cannot use a normal B-tree index, so it scans. `'A%'` can use one.
- SQL Server also supports character sets: `'[A-C]%'`.

## Is BETWEEN inclusive?

Yes. `x BETWEEN a AND b` means `x >= a AND x <= b`, so both ends are included. `a` must be the lower value; `BETWEEN 100 AND 50` returns nothing.

```sql
SELECT name FROM employee WHERE salary BETWEEN 90000 AND 120000;   -- includes 90000 and 120000
```

The classic trap is **dates with a time part**:

```sql
-- Misses orders placed on 31 March after 00:00:00 if order_date is a timestamp
WHERE order_date BETWEEN '2025-03-01' AND '2025-03-31'

-- Safe: half-open range
WHERE order_date >= '2025-03-01' AND order_date < '2025-04-01'
```

`NOT BETWEEN` excludes both ends. With strings, `BETWEEN 'A' AND 'C'` does not include `'Cat'`, because `'Cat' > 'C'`.

## What is the difference between COUNT(*), COUNT(col) and COUNT(DISTINCT col)?

| Expression | Counts |
|---|---|
| `COUNT(*)` | All rows, including rows where every column is NULL |
| `COUNT(1)` | Same as `COUNT(*)`: no performance difference in modern databases |
| `COUNT(col)` | Rows where `col` is **not NULL** |
| `COUNT(DISTINCT col)` | Distinct non-NULL values of `col` |

Example: emails `a@x.com`, `a@x.com`, `b@x.com`, `NULL`:

```sql
SELECT COUNT(*),               -- 4
       COUNT(email),           -- 3
       COUNT(DISTINCT email)   -- 2
FROM employee;
```

A useful consequence: after a `LEFT JOIN`, `COUNT(child.id)` gives 0 for parents with no children, while `COUNT(*)` gives 1.

## How do aggregate functions treat NULL values?

`SUM`, `AVG`, `MIN`, `MAX` and `COUNT(col)` **ignore NULLs**. Only `COUNT(*)` counts every row.

For bonuses `1000`, `NULL`, `3000`:

```sql
SELECT SUM(bonus),                  -- 4000
       AVG(bonus),                  -- 2000  (4000 / 2, the NULL row is not counted)
       AVG(COALESCE(bonus, 0)),     -- 1333.33 (4000 / 3)
       COUNT(bonus),                -- 2
       COUNT(*)                     -- 3
FROM employee;
```

On an **empty set**, `COUNT` returns 0 but `SUM`, `AVG`, `MIN` and `MAX` return NULL. Wrap with `COALESCE(SUM(x), 0)` when you need a number. Also, in SQL Server `AVG` of an integer column returns an integer (truncated), so cast first: `AVG(CAST(x AS DECIMAL(10,2)))`.

## What is the difference between DISTINCT and GROUP BY?

Both can return unique combinations, and for that simple case they usually produce the same plan:

```sql
SELECT DISTINCT dept_id FROM employee;
SELECT dept_id FROM employee GROUP BY dept_id;
```

The difference is intent and power:

- `DISTINCT` removes duplicate **result rows**. It applies to the whole select list.
- `GROUP BY` forms **groups** so you can compute aggregates per group and filter them with `HAVING`.

```sql
SELECT dept_id, COUNT(*) AS headcount, AVG(salary) AS avg_salary
FROM employee
GROUP BY dept_id
HAVING COUNT(*) > 2;
```

`DISTINCT` treats all NULLs as one value, the same way `GROUP BY` puts all NULLs in one group. `COUNT(DISTINCT col)` combines the two ideas.

## What do UNION, INTERSECT and EXCEPT do?

They combine the results of two queries **vertically**. Both queries need the same number of columns with compatible types, and column names come from the first query.

| Operator | Returns |
|---|---|
| `UNION` | Rows from either query, duplicates removed |
| `UNION ALL` | Rows from either query, duplicates kept (faster, no sort) |
| `INTERSECT` | Rows that appear in both queries |
| `EXCEPT` | Rows in the first query but not the second (Oracle calls it `MINUS`) |

```sql
-- Cities that have both customers and departments
SELECT city FROM customer
INTERSECT
SELECT location FROM department;

-- Customer cities with no department
SELECT city FROM customer
EXCEPT
SELECT location FROM department;
```

`ORDER BY` goes once, at the end. MySQL supports `INTERSECT` and `EXCEPT` only from 8.0.31; on older versions use `IN` / `EXISTS` and `NOT EXISTS`. Unlike `NOT IN`, these operators treat NULLs as equal to each other.
