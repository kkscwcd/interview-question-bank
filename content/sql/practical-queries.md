---
title: Practical SQL Queries
order: 2
---

## What sample tables are used in these query questions?

Every query in this topic runs against the tables below. The syntax is ANSI SQL and runs as written on PostgreSQL; dialect notes are given where MySQL, Oracle or SQL Server differ.

```sql
CREATE TABLE department (
  id       INT PRIMARY KEY,
  name     VARCHAR(50) NOT NULL,
  location VARCHAR(50)
);

CREATE TABLE employee (
  id         INT PRIMARY KEY,
  name       VARCHAR(50)   NOT NULL,
  salary     DECIMAL(10,2) NOT NULL,
  dept_id    INT,
  manager_id INT,
  hire_date  DATE          NOT NULL,
  email      VARCHAR(100),
  FOREIGN KEY (dept_id)    REFERENCES department(id),
  FOREIGN KEY (manager_id) REFERENCES employee(id)
);

CREATE TABLE customer (
  id   INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  city VARCHAR(50)
);

CREATE TABLE orders (
  id          INT PRIMARY KEY,
  customer_id INT NOT NULL REFERENCES customer(id),
  order_date  DATE NOT NULL,
  amount      DECIMAL(10,2) NOT NULL
);

CREATE TABLE login (
  user_id    INT  NOT NULL,
  login_date DATE NOT NULL
);

INSERT INTO department (id, name, location) VALUES
  (1, 'Engineering', 'Bangalore'),
  (2, 'Sales',       'Mumbai'),
  (3, 'HR',          'Pune'),
  (4, 'Marketing',   'Delhi');          -- has no employees

INSERT INTO employee (id, name, salary, dept_id, manager_id, hire_date, email) VALUES
  (1, 'Asha',  150000, 1,    NULL, '2019-01-10', 'asha@corp.com'),
  (2, 'Ravi',  120000, 1,    1,    '2020-03-15', 'ravi@corp.com'),
  (3, 'Meera', 120000, 1,    1,    '2021-07-01', 'meera@corp.com'),
  (4, 'John',   90000, 1,    2,    '2022-02-20', 'john@corp.com'),
  (5, 'Priya', 110000, 2,    1,    '2020-11-05', 'priya@corp.com'),
  (6, 'Karan', 115000, 2,    5,    '2023-05-12', 'karan@corp.com'),
  (7, 'Neha',   85000, 2,    5,    '2024-01-08', 'neha@corp.com'),
  (8, 'Sam',    70000, 3,    1,    '2021-09-30', 'sam@corp.com'),
  (9, 'Leo',    95000, NULL, 1,    '2024-06-01', 'john@corp.com');  -- no department, duplicate email

INSERT INTO customer (id, name, city) VALUES
  (1, 'Alice', 'Mumbai'), (2, 'Bob', 'Pune'), (3, 'Chen', 'Delhi'), (4, 'Dana', 'Mumbai');  -- Dana never orders

INSERT INTO orders (id, customer_id, order_date, amount) VALUES
  (101, 1, '2025-01-05', 250), (102, 2, '2025-01-20', 400), (103, 1, '2025-02-10', 100),
  (104, 3, '2025-02-25', 150), (105, 1, '2025-03-15', 300), (106, 2, '2025-03-02',  80),
  (107, 3, '2025-03-28', 220);

INSERT INTO login (user_id, login_date) VALUES
  (1, '2025-01-01'), (1, '2025-01-02'), (1, '2025-01-03'), (1, '2025-01-05'),
  (2, '2025-01-01'), (2, '2025-01-03'), (2, '2025-01-04');
```

Quick view of `employee`, which most questions use:

| id | name | salary | dept_id | manager_id | hire_date | email |
|---|---|---|---|---|---|---|
| 1 | Asha | 150000 | 1 | NULL | 2019-01-10 | asha@corp.com |
| 2 | Ravi | 120000 | 1 | 1 | 2020-03-15 | ravi@corp.com |
| 3 | Meera | 120000 | 1 | 1 | 2021-07-01 | meera@corp.com |
| 4 | John | 90000 | 1 | 2 | 2022-02-20 | john@corp.com |
| 5 | Priya | 110000 | 2 | 1 | 2020-11-05 | priya@corp.com |
| 6 | Karan | 115000 | 2 | 5 | 2023-05-12 | karan@corp.com |
| 7 | Neha | 85000 | 2 | 5 | 2024-01-08 | neha@corp.com |
| 8 | Sam | 70000 | 3 | 1 | 2021-09-30 | sam@corp.com |
| 9 | Leo | 95000 | NULL | 1 | 2024-06-01 | john@corp.com |

The data is chosen to expose common bugs: a salary tie (Ravi and Meera), an employee with no department (Leo), a department with no employees (Marketing), a duplicate email, and an employee who earns more than her manager (Karan earns more than Priya).

Dialect notes for the setup:

- **Oracle**: use `DATE '2019-01-10'` literals (plain strings depend on `NLS_DATE_FORMAT`), and before 23ai insert one row per `INSERT` or use `INSERT ALL`.
- **MySQL**: the inline `REFERENCES` on `orders.customer_id` is parsed but ignored; use a table-level `FOREIGN KEY` clause as in `employee` if you want it enforced.

## Find the second highest salary.

The distinct salaries are 150000, 120000 (twice), 115000 ... so the answer is **120000**.

```sql
-- 1. MAX below the MAX (works on every database and version)
SELECT MAX(salary) AS second_highest
FROM employee
WHERE salary < (SELECT MAX(salary) FROM employee);

-- 2. Skip the top distinct salary
SELECT DISTINCT salary
FROM employee
ORDER BY salary DESC
OFFSET 1 ROWS FETCH NEXT 1 ROWS ONLY;      -- MySQL: LIMIT 1 OFFSET 1

-- 3. DENSE_RANK (needs window functions: MySQL 8+)
SELECT DISTINCT salary
FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
      FROM employee) t
WHERE rnk = 2;
```

- `DISTINCT` matters in method 2. Without it the query happens to work on this data, but with salaries 150, 150, 120 it would wrongly return 150.
- Method 1 returns **NULL** when there is no second salary, because `MAX` of an empty set is NULL. Methods 2 and 3 return **no row**.
- To get the people, not just the number: `SELECT name, salary FROM employee WHERE salary = (<method 1>)` returns Ravi and Meera.

## Find the Nth (e.g. 3rd) highest salary. Show several methods.

Example with **N = 3** (answer: **115000**). Each method treats duplicates as one salary.

**1. LIMIT/OFFSET with DISTINCT** (skip N-1 distinct salaries):

```sql
SELECT DISTINCT salary
FROM employee
ORDER BY salary DESC
LIMIT 1 OFFSET 2;                              -- MySQL, PostgreSQL, SQLite

-- ANSI: PostgreSQL, Oracle 12c+, SQL Server 2012+
SELECT DISTINCT salary
FROM employee
ORDER BY salary DESC
OFFSET 2 ROWS FETCH NEXT 1 ROWS ONLY;

-- SQL Server with TOP: take the top 3 distinct, then the smallest of them
SELECT TOP 1 salary
FROM (SELECT DISTINCT TOP 3 salary FROM employee ORDER BY salary DESC) t
ORDER BY salary ASC;
```

**2. Correlated subquery with COUNT(DISTINCT)**: the Nth highest salary has exactly N-1 distinct salaries above it.

```sql
SELECT DISTINCT e1.salary
FROM employee e1
WHERE 2 = (SELECT COUNT(DISTINCT e2.salary)     -- N - 1
           FROM employee e2
           WHERE e2.salary > e1.salary);
```

Works on any version (including MySQL 5.7) but is O(n²). If `salary` were nullable, add `e1.salary IS NOT NULL`, or a NULL salary would match for N = 1.

**3. DENSE_RANK** (clearest, MySQL 8+):

```sql
SELECT DISTINCT salary
FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
      FROM employee) t
WHERE rnk = 3;
```

**4. MAX with NOT IN** (repeat the idea N-1 times, fine for small N):

```sql
-- Second highest
SELECT MAX(salary) FROM employee
WHERE salary NOT IN (SELECT MAX(salary) FROM employee);

-- Nth highest, SQL Server: exclude the top N-1 distinct salaries
SELECT MAX(salary) FROM employee
WHERE salary NOT IN (SELECT DISTINCT TOP 2 salary FROM employee ORDER BY salary DESC);
```

MySQL does not allow `LIMIT` inside an `IN` subquery, so the second form needs `TOP` or the other methods.

Row-limiting syntax by database:

| Database | First N rows | Skip M, take N |
|---|---|---|
| MySQL, PostgreSQL, SQLite | `LIMIT n` | `LIMIT n OFFSET m` |
| ANSI (PostgreSQL, Oracle 12c+, SQL Server 2012+) | `FETCH FIRST n ROWS ONLY` | `OFFSET m ROWS FETCH NEXT n ROWS ONLY` |
| SQL Server | `SELECT TOP n ...` | `OFFSET m ROWS FETCH NEXT n ROWS ONLY` (requires `ORDER BY`) |
| Oracle 11g and older | `WHERE ROWNUM <= n` on an ordered subquery | Nested `ROWNUM` subqueries |

## How should an Nth highest salary query handle ties and a missing Nth value?

**Ties**: decide whether duplicates count once. Usually "third highest salary" means the third **distinct** value, so use `DENSE_RANK` or `DISTINCT`. Compare on our data:

| salary | ROW_NUMBER | RANK | DENSE_RANK |
|---|---|---|---|
| 150000 | 1 | 1 | 1 |
| 120000 | 2 | 2 | 2 |
| 120000 | 3 | 2 | 2 |
| 115000 | 4 | 4 | 3 |

- `ROW_NUMBER() = 3` returns 120000 (wrong, it is a duplicate).
- `RANK() = 3` returns **nothing**, because rank 3 is skipped.
- `DENSE_RANK() = 3` returns 115000 (correct).

**No Nth row**: with N = 10 there is no answer. `LIMIT/OFFSET` and `WHERE rnk = 10` return an empty result, which many callers (and LeetCode 176/177) expect as **NULL**. Wrap the query in a scalar subquery or an aggregate:

```sql
-- Scalar subquery: returns one row containing NULL
SELECT (SELECT DISTINCT salary FROM employee
        ORDER BY salary DESC
        LIMIT 1 OFFSET 9) AS nth_salary;

-- Aggregate over an empty set is NULL
SELECT MAX(salary) AS nth_salary
FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk FROM employee) t
WHERE rnk = 10;
```

As a MySQL function, compute N-1 first, because `LIMIT` does not accept an expression such as `N - 1`:

```sql
CREATE FUNCTION nth_highest_salary(n INT) RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
  SET n = n - 1;
  RETURN (SELECT DISTINCT salary FROM employee ORDER BY salary DESC LIMIT 1 OFFSET n);
END
```

## Find the third highest salary in each department.

```sql
SELECT d.name AS dept, t.name, t.salary
FROM (SELECT e.name, e.salary, e.dept_id,
             DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS rnk
      FROM employee e) t
JOIN department d ON d.id = t.dept_id
WHERE t.rnk = 3;
```

| dept | name | salary |
|---|---|---|
| Engineering | John | 90000 |
| Sales | Neha | 85000 |

`PARTITION BY` restarts the ranking for each department. HR has only one salary, so it has no row. Without window functions (MySQL 5.7), use the correlated count per department:

```sql
SELECT e1.dept_id, e1.name, e1.salary
FROM employee e1
WHERE 2 = (SELECT COUNT(DISTINCT e2.salary)
           FROM employee e2
           WHERE e2.dept_id = e1.dept_id
             AND e2.salary > e1.salary);
```

## Find the highest salary in each department along with the employee's name.

`SELECT dept_id, name, MAX(salary) ... GROUP BY dept_id` is the classic wrong answer: `name` is not grouped, so it is an error in strict SQL and a random name in old MySQL. Get the max per group first, then join back:

```sql
-- 1. Join to the grouped maximum
SELECT d.name AS dept, e.name, e.salary
FROM employee e
JOIN (SELECT dept_id, MAX(salary) AS max_salary
      FROM employee
      GROUP BY dept_id) m
  ON m.dept_id = e.dept_id AND m.max_salary = e.salary
JOIN department d ON d.id = e.dept_id;

-- 2. Correlated subquery
SELECT e.dept_id, e.name, e.salary
FROM employee e
WHERE e.salary = (SELECT MAX(x.salary) FROM employee x WHERE x.dept_id = e.dept_id);

-- 3. Row-value IN (MySQL, PostgreSQL, Oracle; not SQL Server)
SELECT dept_id, name, salary
FROM employee
WHERE (dept_id, salary) IN (SELECT dept_id, MAX(salary) FROM employee GROUP BY dept_id);
```

| dept | name | salary |
|---|---|---|
| Engineering | Asha | 150000 |
| Sales | Karan | 115000 |
| HR | Sam | 70000 |

All three return every employee who ties for the top salary. The window function version is shown in the window functions section below. Leo (no department) is dropped because `NULL = NULL` is not true in the join or subquery.

## Find employees who earn more than their manager.

Join the table to itself: one alias for the employee, one for the manager.

```sql
SELECT e.name AS employee, e.salary,
       m.name AS manager,  m.salary AS manager_salary
FROM employee e
JOIN employee m ON m.id = e.manager_id
WHERE e.salary > m.salary;
```

| employee | salary | manager | manager_salary |
|---|---|---|---|
| Karan | 115000 | Priya | 110000 |

The inner join drops Asha, who has no manager, which is what we want here.

## Find employees who earn more than the average salary of their department.

```sql
-- 1. Correlated subquery
SELECT e.name, e.dept_id, e.salary
FROM employee e
WHERE e.salary > (SELECT AVG(x.salary) FROM employee x WHERE x.dept_id = e.dept_id);

-- 2. Window function: one pass over the table
SELECT name, dept_id, salary, dept_avg
FROM (SELECT name, dept_id, salary,
             AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg
      FROM employee) t
WHERE salary > dept_avg;

-- 3. Join to a grouped derived table
SELECT e.name, e.dept_id, e.salary
FROM employee e
JOIN (SELECT dept_id, AVG(salary) AS avg_salary FROM employee GROUP BY dept_id) a
  ON a.dept_id = e.dept_id
WHERE e.salary > a.avg_salary;
```

Averages: Engineering 120000, Sales 103333.33, HR 70000. Result: **Asha**, **Priya** and **Karan**. Ravi and Meera earn exactly the average, so `>` excludes them. Note that method 2 keeps Leo in a NULL partition of his own and compares him to himself, so he is not returned either.

## Show INNER JOIN and LEFT JOIN between employee and department with the expected rows.

**INNER JOIN** returns only matching pairs:

```sql
SELECT e.name AS employee, d.name AS dept
FROM employee e
INNER JOIN department d ON d.id = e.dept_id;
```

| employee | dept |
|---|---|
| Asha | Engineering |
| Ravi | Engineering |
| Meera | Engineering |
| John | Engineering |
| Priya | Sales |
| Karan | Sales |
| Neha | Sales |
| Sam | HR |

8 rows. Leo (NULL `dept_id`) and Marketing (no employees) are missing.

**LEFT JOIN** keeps every row from the left table and fills NULLs where there is no match:

```sql
SELECT e.name AS employee, d.name AS dept
FROM employee e
LEFT JOIN department d ON d.id = e.dept_id;
```

9 rows: the 8 above plus `Leo | NULL`. Row order is not guaranteed without `ORDER BY`.

## Show RIGHT JOIN and FULL OUTER JOIN between employee and department with the expected rows.

**RIGHT JOIN** keeps every row from the right table:

```sql
SELECT e.name AS employee, d.name AS dept
FROM employee e
RIGHT JOIN department d ON d.id = e.dept_id;
```

9 rows: the 8 matching rows plus `NULL | Marketing`. Any right join can be written as a left join by swapping the tables, which most teams prefer for readability.

**FULL OUTER JOIN** keeps unmatched rows from both sides:

```sql
SELECT e.name AS employee, d.name AS dept
FROM employee e
FULL OUTER JOIN department d ON d.id = e.dept_id;
```

10 rows: the 8 matches, plus `Leo | NULL` and `NULL | Marketing`.

Summary of row counts on the sample data:

| Join | Rows |
|---|---|
| INNER | 8 |
| LEFT (employee left) | 9 |
| RIGHT (department right) | 9 |
| FULL OUTER | 10 |
| CROSS | 9 × 4 = 36 |

## How do you simulate a FULL OUTER JOIN in MySQL?

MySQL has no `FULL OUTER JOIN`. Combine a left join with the unmatched rows of a right join:

```sql
SELECT e.name AS employee, d.name AS dept
FROM employee e
LEFT JOIN department d ON d.id = e.dept_id

UNION ALL

SELECT e.name, d.name
FROM employee e
RIGHT JOIN department d ON d.id = e.dept_id
WHERE e.id IS NULL;            -- only departments with no employee
```

This returns the same 10 rows. The common shortcut `LEFT JOIN ... UNION ... RIGHT JOIN` also works, but `UNION` removes duplicates, so it would wrongly merge two genuinely identical result rows (for example two employees with the same name in the same department). `UNION ALL` with the `IS NULL` filter is correct and faster.

## List each employee with their manager's name.

Self join, using `LEFT JOIN` so the top manager still appears:

```sql
SELECT e.name AS employee,
       COALESCE(m.name, '(no manager)') AS manager
FROM employee e
LEFT JOIN employee m ON m.id = e.manager_id
ORDER BY e.id;
```

| employee | manager |
|---|---|
| Asha | (no manager) |
| Ravi | Asha |
| Meera | Asha |
| John | Ravi |
| Priya | Asha |
| Karan | Priya |
| Neha | Priya |
| Sam | Asha |
| Leo | Asha |

With an `INNER JOIN`, Asha would disappear.

## Find managers and the number of people who report directly to them.

```sql
SELECT m.name AS manager, COUNT(*) AS direct_reports
FROM employee e
JOIN employee m ON m.id = e.manager_id
GROUP BY m.id, m.name
ORDER BY direct_reports DESC;
```

| manager | direct_reports |
|---|---|
| Asha | 5 |
| Priya | 2 |
| Ravi | 1 |

To list employees who manage nobody, use an anti-join: `WHERE NOT EXISTS (SELECT 1 FROM employee r WHERE r.manager_id = e.id)`. Avoid `NOT IN (SELECT manager_id FROM employee)`: Asha's `manager_id` is NULL, so it returns nothing (see the `NOT IN` trap question below).

## Show the full management hierarchy with a recursive CTE.

Start with the top manager (the **anchor**), then repeatedly join employees to the rows found so far (the **recursive member**):

```sql
WITH RECURSIVE org AS (
  SELECT id, name, manager_id, 1 AS lvl,
         CAST(name AS VARCHAR(1000)) AS path
  FROM employee
  WHERE manager_id IS NULL                      -- anchor: the CEO

  UNION ALL

  SELECT e.id, e.name, e.manager_id, o.lvl + 1,
         CAST(o.path || ' > ' || e.name AS VARCHAR(1000))
  FROM employee e
  JOIN org o ON e.manager_id = o.id             -- recursive step: direct reports
)
SELECT lvl, name, path
FROM org
ORDER BY path;
```

| lvl | name | path |
|---|---|---|
| 1 | Asha | Asha |
| 2 | Leo | Asha > Leo |
| 2 | Meera | Asha > Meera |
| 2 | Priya | Asha > Priya |
| 3 | Karan | Asha > Priya > Karan |
| 3 | Neha | Asha > Priya > Neha |
| 2 | Ravi | Asha > Ravi |
| 3 | John | Asha > Ravi > John |
| 2 | Sam | Asha > Sam |

- To get everyone under one manager, change the anchor to `WHERE id = 5` (Priya, Karan, Neha).
- The recursion stops when a step returns no rows. Bad data with a cycle (A manages B, B manages A) would loop forever; add `WHERE o.lvl < 20` as a guard.
- Dialects: SQL Server and Oracle write `WITH org AS (...)` without `RECURSIVE` (SQL Server concatenates with `+`). MySQL 8+ uses `WITH RECURSIVE` but needs `CONCAT(o.path, ' > ', e.name)` and `CAST(... AS CHAR(1000))`. Oracle also has the older `CONNECT BY PRIOR id = manager_id`. MySQL 5.7 has no CTEs at all.

## When would you use a CROSS JOIN? Give an example.

A **CROSS JOIN** returns every combination of rows (a Cartesian product): 9 employees × 4 departments = 36 rows. It has no `ON` clause.

Real uses:

- **Build a grid for a report** so that missing combinations show as zero, for example every department for every month:

```sql
SELECT d.name AS dept, m.month_start, COUNT(e.id) AS hires
FROM department d
CROSS JOIN (SELECT DATE '2024-01-01' AS month_start
            UNION ALL SELECT DATE '2024-02-01'
            UNION ALL SELECT DATE '2024-03-01') m
LEFT JOIN employee e
       ON e.dept_id = d.id
      AND e.hire_date >= m.month_start
      AND e.hire_date <  m.month_start + INTERVAL '1' MONTH
GROUP BY d.name, m.month_start
ORDER BY d.name, m.month_start;
```

- Generate all product variants: sizes × colours.
- Apply a single-row settings table or a one-row aggregate to every row.

The danger is an **accidental** cross join: forgetting the join condition in old comma syntax (`FROM a, b WHERE ...`) multiplies the rows.

## Find customers who have never placed an order.

```sql
-- 1. LEFT JOIN and keep the unmatched rows
SELECT c.id, c.name
FROM customer c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;

-- 2. NOT EXISTS (usually the clearest and as fast as any)
SELECT c.id, c.name
FROM customer c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);

-- 3. NOT IN: safe only because orders.customer_id is NOT NULL
SELECT id, name
FROM customer
WHERE id NOT IN (SELECT customer_id FROM orders);

-- 4. EXCEPT
SELECT id FROM customer
EXCEPT
SELECT customer_id FROM orders;
```

Result: **Dana**. In method 1, test a column that cannot be NULL in a real match (the primary key `o.id`), not a nullable column.

## Find departments that have no employees.

```sql
-- LEFT JOIN anti-join
SELECT d.id, d.name
FROM department d
LEFT JOIN employee e ON e.dept_id = d.id
WHERE e.id IS NULL;

-- NOT EXISTS
SELECT d.id, d.name
FROM department d
WHERE NOT EXISTS (SELECT 1 FROM employee e WHERE e.dept_id = d.id);
```

Result: **Marketing**.

This is where `NOT IN` breaks: `WHERE d.id NOT IN (SELECT dept_id FROM employee)` returns **no rows**, because Leo's `dept_id` is NULL. Fix it with `WHERE dept_id IS NOT NULL` inside the subquery, or use `NOT EXISTS`.

## Find employees who are not assigned to any department.

```sql
-- dept_id is missing
SELECT id, name FROM employee WHERE dept_id IS NULL;

-- dept_id is missing OR points to a department that does not exist (no FK enforced)
SELECT e.id, e.name
FROM employee e
LEFT JOIN department d ON d.id = e.dept_id
WHERE d.id IS NULL;
```

Result: **Leo**. `WHERE dept_id = NULL` returns nothing, because a comparison with NULL is unknown, never true. The second query also catches orphan rows in databases where the foreign key is not enforced.

## Show the employee count, average, minimum and maximum salary for each department.

```sql
SELECT d.name           AS dept,
       COUNT(e.id)      AS headcount,
       ROUND(AVG(e.salary), 2) AS avg_salary,
       MIN(e.salary)    AS min_salary,
       MAX(e.salary)    AS max_salary,
       SUM(e.salary)    AS total_salary
FROM department d
LEFT JOIN employee e ON e.dept_id = d.id
GROUP BY d.id, d.name
ORDER BY headcount DESC;
```

| dept | headcount | avg_salary | min_salary | max_salary | total_salary |
|---|---|---|---|---|---|
| Engineering | 4 | 120000.00 | 90000 | 150000 | 480000 |
| Sales | 3 | 103333.33 | 85000 | 115000 | 310000 |
| HR | 1 | 70000.00 | 70000 | 70000 | 70000 |
| Marketing | 0 | NULL | NULL | NULL | NULL |

- Starting from `department` with a `LEFT JOIN` keeps Marketing.
- Use `COUNT(e.id)`, not `COUNT(*)`: `COUNT(*)` would count Marketing's NULL-filled row as 1.
- Group by `d.id` as well as `d.name`, in case two departments share a name.

## Find departments with more than two employees.

Filter groups with `HAVING`, which runs after `GROUP BY` (`WHERE` runs before it and cannot see `COUNT`):

```sql
SELECT d.name AS dept, COUNT(*) AS headcount
FROM employee e
JOIN department d ON d.id = e.dept_id
GROUP BY d.id, d.name
HAVING COUNT(*) > 2;
```

Result: Engineering (4) and Sales (3). Standard SQL, PostgreSQL, Oracle and SQL Server do not let you use the `headcount` alias in `HAVING` (MySQL does), so repeat the expression.

## What percentage of employees work in each department?

```sql
SELECT COALESCE(d.name, 'No department') AS dept,
       COUNT(*) AS headcount,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM employee e
LEFT JOIN department d ON d.id = e.dept_id
GROUP BY d.name
ORDER BY headcount DESC;
```

| dept | headcount | pct |
|---|---|---|
| Engineering | 4 | 44.44 |
| Sales | 3 | 33.33 |
| HR | 1 | 11.11 |
| No department | 1 | 11.11 |

- `SUM(COUNT(*)) OVER ()` is a window over the grouped result: the total of all group counts (9).
- Multiply by `100.0`, not `100`. With integers, `4 / 9` is 0 in PostgreSQL, SQL Server and SQLite.
- Without window functions, divide by a scalar subquery: `100.0 * COUNT(*) / (SELECT COUNT(*) FROM employee)`.

## Find the customer with the highest total order amount.

```sql
SELECT c.name, SUM(o.amount) AS total_spent
FROM customer c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY total_spent DESC
FETCH FIRST 1 ROWS WITH TIES;
```

Totals: Alice 650, Bob 480, Chen 370, so the answer is **Alice**.

`WITH TIES` returns every customer tied for first place (PostgreSQL 13+, Oracle 12c+; SQL Server: `SELECT TOP 1 WITH TIES`). MySQL has no `WITH TIES`: `LIMIT 1` returns just one, so for a ties-safe answer rank the totals:

```sql
SELECT name, total_spent
FROM (SELECT c.name, SUM(o.amount) AS total_spent,
             RANK() OVER (ORDER BY SUM(o.amount) DESC) AS rnk
      FROM customer c
      JOIN orders o ON o.customer_id = c.id
      GROUP BY c.id, c.name) t
WHERE rnk = 1;
```

## How do you pivot rows into columns, for example hires per year per department?

Use conditional aggregation: one `SUM(CASE ...)` per output column.

```sql
SELECT EXTRACT(YEAR FROM hire_date) AS hire_year,
       SUM(CASE WHEN dept_id = 1 THEN 1 ELSE 0 END) AS engineering,
       SUM(CASE WHEN dept_id = 2 THEN 1 ELSE 0 END) AS sales,
       SUM(CASE WHEN dept_id = 3 THEN 1 ELSE 0 END) AS hr
FROM employee
GROUP BY EXTRACT(YEAR FROM hire_date)
ORDER BY hire_year;
```

| hire_year | engineering | sales | hr |
|---|---|---|---|
| 2019 | 1 | 0 | 0 |
| 2020 | 1 | 1 | 0 |
| 2021 | 1 | 0 | 1 |
| 2022 | 1 | 0 | 0 |
| 2023 | 0 | 1 | 0 |
| 2024 | 0 | 1 | 0 |

- Use `SUM(CASE WHEN ... THEN salary ELSE 0 END)` to pivot amounts instead of counts.
- PostgreSQL also has `COUNT(*) FILTER (WHERE dept_id = 1)`. SQL Server and Oracle have a `PIVOT` operator. SQL Server uses `YEAR(hire_date)` instead of `EXTRACT`.
- Columns must be known in advance. For a dynamic list of columns you need dynamic SQL or pivoting in the application.

## How do you get a comma-separated list of employee names per department?

```sql
-- PostgreSQL
SELECT d.name AS dept, STRING_AGG(e.name, ', ' ORDER BY e.name) AS employees
FROM department d
JOIN employee e ON e.dept_id = d.id
GROUP BY d.name;

-- SQL Server 2017+
SELECT d.name AS dept, STRING_AGG(e.name, ', ') WITHIN GROUP (ORDER BY e.name) AS employees
FROM department d JOIN employee e ON e.dept_id = d.id
GROUP BY d.name;

-- MySQL
SELECT d.name AS dept, GROUP_CONCAT(e.name ORDER BY e.name SEPARATOR ', ') AS employees
FROM department d JOIN employee e ON e.dept_id = d.id
GROUP BY d.name;

-- Oracle
SELECT d.name AS dept, LISTAGG(e.name, ', ') WITHIN GROUP (ORDER BY e.name) AS employees
FROM department d JOIN employee e ON e.dept_id = d.id
GROUP BY d.name;
```

| dept | employees |
|---|---|
| Engineering | Asha, John, Meera, Ravi |
| HR | Sam |
| Sales | Karan, Neha, Priya |

MySQL silently cuts `GROUP_CONCAT` output at `group_concat_max_len` (1024 bytes by default); raise it for long lists.

## Find duplicate email addresses.

```sql
SELECT email, COUNT(*) AS occurrences
FROM employee
GROUP BY email
HAVING COUNT(*) > 1;
```

Result: `john@corp.com | 2`.

To see the **full rows** involved, not just the email:

```sql
-- Window function
SELECT id, name, email
FROM (SELECT e.*, COUNT(*) OVER (PARTITION BY email) AS cnt FROM employee e) t
WHERE cnt > 1;

-- Join back to the duplicate list (works without window functions)
SELECT e.id, e.name, e.email
FROM employee e
JOIN (SELECT email FROM employee GROUP BY email HAVING COUNT(*) > 1) d
  ON d.email = e.email;
```

Both return John (4) and Leo (9). If case or spaces may differ (`John@Corp.com `), group by `LOWER(TRIM(email))`. NULL emails form one group in `GROUP BY`, so add `WHERE email IS NOT NULL` if missing emails should not count as duplicates.

## Delete duplicate rows, keeping the one with the lowest id.

Here that means deleting Leo (id 9), whose email duplicates John's (id 4). Run the matching `SELECT` first and do it inside a transaction.

**ROW_NUMBER** (PostgreSQL, Oracle, SQL Server, MySQL 8+):

```sql
DELETE FROM employee
WHERE id IN (
  SELECT id
  FROM (SELECT id,
               ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
        FROM employee) t
  WHERE rn > 1
);
```

SQL Server can delete through the CTE directly:

```sql
WITH ranked AS (
  SELECT id, ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
  FROM employee
)
DELETE FROM ranked WHERE rn > 1;
```

**Self join**: delete every row that has a twin with a smaller id.

```sql
-- PostgreSQL
DELETE FROM employee e1
USING employee e2
WHERE e1.email = e2.email
  AND e1.id > e2.id;

-- MySQL (multi-table DELETE)
DELETE e1
FROM employee e1
JOIN employee e2 ON e1.email = e2.email AND e1.id > e2.id;
```

**Keep MIN(id) per group** (any database):

```sql
DELETE FROM employee
WHERE id NOT IN (SELECT MIN(id) FROM employee GROUP BY email);
```

MySQL rejects that last form with error 1093 ("can't specify target table for update in FROM clause"). Wrap the subquery in a derived table so it is materialized first:

```sql
DELETE FROM employee
WHERE id NOT IN (SELECT keep_id
                 FROM (SELECT MIN(id) AS keep_id FROM employee GROUP BY email) k);
```

Afterwards, add `UNIQUE (email)` so duplicates cannot come back. In real data, check foreign keys first: deleting a row that other rows reference (for example as `manager_id`) fails or cascades.

## How do you count duplicate rows?

There are three different numbers, so clarify which one is wanted:

```sql
-- How many emails are duplicated? (1: john@corp.com)
SELECT COUNT(*) AS duplicated_emails
FROM (SELECT email FROM employee GROUP BY email HAVING COUNT(*) > 1) d;

-- How many rows are involved in duplication? (2: John and Leo)
SELECT SUM(cnt) AS rows_involved
FROM (SELECT COUNT(*) AS cnt FROM employee GROUP BY email HAVING COUNT(*) > 1) d;

-- How many extra rows would a de-duplication delete? (1: Leo)
SELECT COUNT(*) - COUNT(DISTINCT email) AS extra_rows
FROM employee;
```

The last query is slightly off if `email` has NULLs: `COUNT(*)` counts NULL rows while `COUNT(DISTINCT email)` ignores them, so every NULL is counted as an extra row.

## Find the top 3 earners in each department.

```sql
SELECT dept, name, salary, rnk
FROM (SELECT d.name AS dept, e.name, e.salary,
             DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS rnk
      FROM employee e
      JOIN department d ON d.id = e.dept_id) t
WHERE rnk <= 3
ORDER BY dept, rnk;
```

| dept | name | salary | rnk |
|---|---|---|---|
| Engineering | Asha | 150000 | 1 |
| Engineering | Ravi | 120000 | 2 |
| Engineering | Meera | 120000 | 2 |
| Engineering | John | 90000 | 3 |
| HR | Sam | 70000 | 1 |
| Sales | Karan | 115000 | 1 |
| Sales | Priya | 110000 | 2 |
| Sales | Neha | 85000 | 3 |

Pick the function that matches the requirement:

- `DENSE_RANK() <= 3`: top 3 **salary levels**; Engineering returns 4 people because of the tie.
- `RANK() <= 3`: top 3 positions; ties may push the count above 3, and a rank can be skipped.
- `ROW_NUMBER() <= 3`: exactly 3 people; add a tie-breaker (`ORDER BY e.salary DESC, e.id`) so the result is repeatable.

You cannot filter on a window function in `WHERE` of the same query, hence the derived table (or a CTE). Without window functions:

```sql
SELECT e1.dept_id, e1.name, e1.salary
FROM employee e1
WHERE e1.dept_id IS NOT NULL          -- otherwise Leo matches: his count is 0
  AND (SELECT COUNT(DISTINCT e2.salary)
       FROM employee e2
       WHERE e2.dept_id = e1.dept_id AND e2.salary > e1.salary) < 3;
```

## Find the top earner in each department with a window function, keeping ties.

```sql
SELECT dept_id, name, salary
FROM (SELECT dept_id, name, salary,
             RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
      FROM employee
      WHERE dept_id IS NOT NULL) t
WHERE rnk = 1;
```

Result: Asha (1), Karan (2), Sam (3).

Use `RANK` (or `DENSE_RANK`, which is the same for rank 1), **not** `ROW_NUMBER`. If two people share a department's top salary, `RANK` returns both, while `ROW_NUMBER` silently picks one at random. The `WHERE dept_id IS NOT NULL` stops Leo being reported as the "top earner" of the NULL department, since `PARTITION BY` groups NULLs together.

## Calculate a running total of salaries in hiring order.

```sql
SELECT name, hire_date, salary,
       SUM(salary) OVER (ORDER BY hire_date, id
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total
FROM employee
ORDER BY hire_date, id;
```

| name | hire_date | salary | running_total |
|---|---|---|---|
| Asha | 2019-01-10 | 150000 | 150000 |
| Ravi | 2020-03-15 | 120000 | 270000 |
| Priya | 2020-11-05 | 110000 | 380000 |
| Meera | 2021-07-01 | 120000 | 500000 |
| Sam | 2021-09-30 | 70000 | 570000 |
| ... | | | ... |
| Leo | 2024-06-01 | 95000 | 955000 |

- With `ORDER BY` but no frame, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. Rows with the same `hire_date` would then get the **same** total (all ties added at once). `ROWS` plus a unique tie-breaker (`id`) gives a true row-by-row total.
- Add `PARTITION BY dept_id` for a running total per department.
- Without window functions, use a correlated subquery: `(SELECT SUM(x.salary) FROM employee x WHERE x.hire_date <= e.hire_date)`, which is O(n²).

## Show each employee's salary difference from the previously hired employee using LAG.

```sql
SELECT name, hire_date, salary,
       LAG(salary) OVER (ORDER BY hire_date)          AS prev_salary,
       salary - LAG(salary) OVER (ORDER BY hire_date) AS diff_from_prev
FROM employee
ORDER BY hire_date;
```

| name | hire_date | salary | prev_salary | diff_from_prev |
|---|---|---|---|---|
| Asha | 2019-01-10 | 150000 | NULL | NULL |
| Ravi | 2020-03-15 | 120000 | 150000 | -30000 |
| Priya | 2020-11-05 | 110000 | 120000 | -10000 |
| Meera | 2021-07-01 | 120000 | 110000 | 10000 |

- The first row has no previous row, so `LAG` returns NULL. Give a default with the third argument: `LAG(salary, 1, 0)`.
- `LEAD` looks forward instead. `LAG(salary, 2)` looks two rows back.
- Typical uses: month-over-month revenue change, days between orders (`order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)`).

## Calculate the cumulative percentage of total salary.

Running total divided by grand total:

```sql
SELECT name, salary,
       ROUND(100.0 * SUM(salary) OVER (ORDER BY salary DESC, id ROWS UNBOUNDED PRECEDING)
                   / SUM(salary) OVER (), 2) AS cumulative_pct
FROM employee
ORDER BY salary DESC, id;
```

| name | salary | cumulative_pct |
|---|---|---|
| Asha | 150000 | 15.71 |
| Ravi | 120000 | 28.27 |
| Meera | 120000 | 40.84 |
| Karan | 115000 | 52.88 |
| ... | | ... |
| Sam | 70000 | 100.00 |

`SUM(salary) OVER ()` with an empty window is the grand total (955000) on every row. This is the basis of Pareto (80/20) analysis. For a percentage of **rows** rather than of the amount, use `CUME_DIST()` or `PERCENT_RANK()`.

## Find the median salary.

The 9 salaries sorted are 70, 85, 90, 95, **110**, 115, 120, 120, 150 (thousands), so the median is **110000**.

```sql
-- PostgreSQL, Oracle
SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) AS median
FROM employee;

-- SQL Server: PERCENTILE_CONT exists only as a window function
SELECT DISTINCT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) OVER () AS median
FROM employee;

-- Portable (any database with window functions, including MySQL 8)
SELECT AVG(salary) AS median
FROM (SELECT salary,
             ROW_NUMBER() OVER (ORDER BY salary) AS rn,
             COUNT(*)     OVER ()                AS cnt
      FROM employee) t
WHERE rn IN (FLOOR((cnt + 1) / 2.0), FLOOR((cnt + 2) / 2.0));
```

The portable version picks the middle row for an odd count (rn 5 of 9) and averages the two middle rows for an even count (rn 5 and 6 of 10). `FLOOR(... / 2.0)` behaves the same whether the database does integer or decimal division. `PERCENTILE_CONT` interpolates between the two middle values; `PERCENTILE_DISC` returns an actual value from the data. Add `PARTITION BY dept_id` for a median per department.

## Find users who logged in on three or more consecutive days.

This is the **gaps and islands** problem. For consecutive dates, `login_date - ROW_NUMBER()` gives the same value for every day in a streak, so it identifies each island:

| user_id | login_date | rn | login_date - rn |
|---|---|---|---|
| 1 | 2025-01-01 | 1 | 2024-12-31 |
| 1 | 2025-01-02 | 2 | 2024-12-31 |
| 1 | 2025-01-03 | 3 | 2024-12-31 |
| 1 | 2025-01-05 | 4 | 2025-01-01 |

```sql
-- PostgreSQL
WITH days AS (
  SELECT DISTINCT user_id, login_date FROM login          -- several logins a day count once
),
islands AS (
  SELECT user_id, login_date,
         login_date - CAST(ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS INT) AS grp
  FROM days
)
SELECT user_id, MIN(login_date) AS streak_start, MAX(login_date) AS streak_end, COUNT(*) AS days
FROM islands
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```

Result: user 1, 2025-01-01 to 2025-01-03, 3 days. User 2's longest streak is 2 days.

Date arithmetic per database: MySQL `DATE_SUB(login_date, INTERVAL rn DAY)`, SQL Server `DATEADD(DAY, -rn, login_date)`, Oracle `login_date - rn`.

A simpler check for exactly "3 in a row" uses `LEAD`:

```sql
SELECT DISTINCT user_id
FROM (SELECT user_id, login_date,
             LEAD(login_date, 2) OVER (PARTITION BY user_id ORDER BY login_date) AS third_day
      FROM (SELECT DISTINCT user_id, login_date FROM login) d) t
WHERE third_day = login_date + 2;      -- MySQL: login_date + INTERVAL 2 DAY
```

## Find the second order of each customer.

```sql
SELECT customer_id, id AS order_id, order_date, amount
FROM (SELECT o.*,
             ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, id) AS rn
      FROM orders o) t
WHERE rn = 2;
```

| customer_id | order_id | order_date | amount |
|---|---|---|---|
| 1 | 103 | 2025-02-10 | 100 |
| 2 | 106 | 2025-03-02 | 80 |
| 3 | 107 | 2025-03-28 | 220 |

`ROW_NUMBER` is right here because we want exactly one order; `id` breaks ties for two orders on the same date. Customers with a single order do not appear. Without window functions, keep orders that have exactly one earlier order:

```sql
SELECT o.*
FROM orders o
WHERE 1 = (SELECT COUNT(*) FROM orders x
           WHERE x.customer_id = o.customer_id
             AND (x.order_date < o.order_date
                  OR (x.order_date = o.order_date AND x.id < o.id)));
```

## Find employees hired in the last 30 days.

```sql
-- PostgreSQL
SELECT name, hire_date FROM employee WHERE hire_date >= CURRENT_DATE - INTERVAL '30 days';

-- MySQL
SELECT name, hire_date FROM employee WHERE hire_date >= CURRENT_DATE - INTERVAL 30 DAY;

-- Oracle
SELECT name, hire_date FROM employee WHERE hire_date >= TRUNC(SYSDATE) - 30;

-- SQL Server
SELECT name, hire_date FROM employee WHERE hire_date >= DATEADD(DAY, -30, CAST(GETDATE() AS DATE));
```

- Keep the column **bare** and do the arithmetic on the constant side. `WHERE DATEDIFF(DAY, hire_date, GETDATE()) <= 30` gives the same rows but cannot use an index on `hire_date`.
- If future dates are possible, add an upper bound: `AND hire_date <= CURRENT_DATE`.
- Decide whether "last 30 days" includes today; with the queries above, today and the 30 days before it are included.

## Count the number of employees hired in each month.

```sql
SELECT EXTRACT(YEAR FROM hire_date)  AS hire_year,
       EXTRACT(MONTH FROM hire_date) AS hire_month,
       COUNT(*) AS hires
FROM employee
GROUP BY EXTRACT(YEAR FROM hire_date), EXTRACT(MONTH FROM hire_date)
ORDER BY hire_year, hire_month;
```

Group by **year and month**, not just month, or January 2020 and January 2024 are added together. Other ways to build the month key:

| Database | Month key |
|---|---|
| PostgreSQL | `date_trunc('month', hire_date)` |
| MySQL | `DATE_FORMAT(hire_date, '%Y-%m')` |
| Oracle | `TRUNC(hire_date, 'MM')` or `TO_CHAR(hire_date, 'YYYY-MM')` |
| SQL Server | `YEAR(hire_date), MONTH(hire_date)` or `DATETRUNC(month, hire_date)` (2022+) |

Months with no hires do not appear. To show them as 0, generate the list of months (PostgreSQL `generate_series`, a recursive CTE, or a calendar table) and `LEFT JOIN` the counts to it.

## How do you get the first and last day of the current month?

| Database | First day | Last day |
|---|---|---|
| PostgreSQL | `date_trunc('month', CURRENT_DATE)::date` | `(date_trunc('month', CURRENT_DATE) + INTERVAL '1 month - 1 day')::date` |
| MySQL | `DATE_FORMAT(CURRENT_DATE, '%Y-%m-01')` | `LAST_DAY(CURRENT_DATE)` |
| Oracle | `TRUNC(SYSDATE, 'MM')` | `LAST_DAY(TRUNC(SYSDATE))` |
| SQL Server | `DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)` | `EOMONTH(GETDATE())` |

For filtering a whole month, it is safer to use the first day of this month and the first day of **next** month as a half-open range, which also works for timestamp columns:

```sql
-- PostgreSQL: orders placed this month
SELECT *
FROM orders
WHERE order_date >= date_trunc('month', CURRENT_DATE)
  AND order_date <  date_trunc('month', CURRENT_DATE) + INTERVAL '1 month';
```

## Find customers who placed an order in every month of a given period.

This is **relational division**: count each customer's distinct months and compare with the number of months in the period.

```sql
SELECT c.id, c.name
FROM customer c
JOIN orders o ON o.customer_id = c.id
WHERE o.order_date >= '2025-01-01' AND o.order_date < '2025-04-01'      -- Q1 2025
GROUP BY c.id, c.name
HAVING COUNT(DISTINCT EXTRACT(MONTH FROM o.order_date)) = 3;
```

Result: **Alice** (January, February and March). Bob missed February and Chen missed January.

- For "every month that appears in the data", replace `3` with a subquery: `(SELECT COUNT(DISTINCT EXTRACT(MONTH FROM order_date)) FROM orders WHERE <same date filter>)`.
- If the period spans more than one year, count distinct **year-month** values (for example `EXTRACT(YEAR FROM o.order_date) * 100 + EXTRACT(MONTH FROM o.order_date)`), not just the month number.

## How do you select odd or even rows?

"Odd rows" only means something for a given order, so number the rows first:

```sql
SELECT id, name
FROM (SELECT id, name, ROW_NUMBER() OVER (ORDER BY id) AS rn FROM employee) t
WHERE MOD(rn, 2) = 1;          -- odd rows; = 0 for even. SQL Server: rn % 2 = 1
```

`WHERE MOD(id, 2) = 1` is a common shortcut, but it filters odd **ids**, not odd positions: it is wrong as soon as ids have gaps from deletes or rolled-back inserts. Oracle 11g can use `ROWNUM` inside a subquery instead of `ROW_NUMBER`.

## How do you get the first N and the last N rows of a table?

Tables have no natural order, so "first" and "last" need an `ORDER BY`.

```sql
-- First 3 by id
SELECT * FROM employee ORDER BY id FETCH FIRST 3 ROWS ONLY;    -- ANSI
SELECT * FROM employee ORDER BY id LIMIT 3;                    -- MySQL, PostgreSQL
SELECT TOP 3 * FROM employee ORDER BY id;                      -- SQL Server

-- Last 3 by id, shown in ascending order
SELECT *
FROM (SELECT * FROM employee ORDER BY id DESC LIMIT 3) t      -- ANSI: FETCH FIRST 3 ROWS ONLY
ORDER BY id;
```

The inner query takes the last 3 by sorting descending; the outer query puts them back in ascending order. In SQL Server use `SELECT TOP 3 ... ORDER BY id DESC` inside. `ORDER BY` without `TOP`/`OFFSET` is not allowed in a SQL Server derived table.

## How do you swap values in a column, such as M and F, with one UPDATE?

Assume a `gender CHAR(1)` column. One `UPDATE` with `CASE` swaps both values at once:

```sql
UPDATE employee
SET gender = CASE gender
               WHEN 'M' THEN 'F'
               WHEN 'F' THEN 'M'
               ELSE gender
             END;
```

No temporary value is needed, because each row's new value is computed from its **old** value. The `ELSE gender` keeps other values and NULLs as they are; without it they would become NULL.

Related question, swapping two **columns**: `UPDATE t SET a = b, b = a` swaps them in standard SQL, PostgreSQL, Oracle and SQL Server, since every right-hand side sees the old row. **MySQL** applies assignments left to right, so both columns end up with the old `b`. In MySQL use a temporary column or variable.

## How do you copy a table's structure, with or without its data?

```sql
-- Structure and data
CREATE TABLE employee_backup AS SELECT * FROM employee;            -- PostgreSQL, MySQL, Oracle
SELECT * INTO employee_backup FROM employee;                       -- SQL Server

-- Structure only: a condition that is never true
CREATE TABLE employee_empty AS SELECT * FROM employee WHERE 1 = 0;
SELECT * INTO employee_empty FROM employee WHERE 1 = 0;            -- SQL Server

-- Structure including indexes and constraints
CREATE TABLE employee_empty LIKE employee;                         -- MySQL
CREATE TABLE employee_empty (LIKE employee INCLUDING ALL);         -- PostgreSQL

-- Copy data into an existing table
INSERT INTO employee_backup SELECT * FROM employee;
```

`CREATE TABLE ... AS SELECT` copies column names and types (and usually `NOT NULL`), but **not** primary keys, indexes, foreign keys, defaults or triggers. List the columns explicitly in `INSERT INTO ... SELECT` in real code, so a column order change cannot shift data into the wrong column.

## How do you UPDATE a table using values from a joined table?

Example: give a 5% raise to employees whose department is in Mumbai. The syntax differs by database:

```sql
-- MySQL
UPDATE employee e
JOIN department d ON d.id = e.dept_id
SET e.salary = e.salary * 1.05
WHERE d.location = 'Mumbai';

-- PostgreSQL
UPDATE employee e
SET salary = e.salary * 1.05
FROM department d
WHERE d.id = e.dept_id
  AND d.location = 'Mumbai';

-- SQL Server
UPDATE e
SET e.salary = e.salary * 1.05
FROM employee e
JOIN department d ON d.id = e.dept_id
WHERE d.location = 'Mumbai';

-- Portable (any database, including Oracle)
UPDATE employee
SET salary = salary * 1.05
WHERE dept_id IN (SELECT id FROM department WHERE location = 'Mumbai');
```

To copy a **value** from another table (not just filter), use a correlated subquery in `SET`, or `MERGE` (Oracle, SQL Server, PostgreSQL 15+). In a joined update, make sure each target row matches only one source row; otherwise the result is undefined or an error. In PostgreSQL do not repeat the target table in `FROM`, or you create a cross join.

## Increase the salary by 10% for everyone in one department.

```sql
-- By id
UPDATE employee
SET salary = salary * 1.10
WHERE dept_id = 2;

-- By department name
UPDATE employee
SET salary = salary * 1.10
WHERE dept_id = (SELECT id FROM department WHERE name = 'Sales');
```

Priya, Karan and Neha become 121000, 126500 and 93500.

- Always run the `WHERE` as a `SELECT` first, and do it in a transaction so you can `ROLLBACK`. An `UPDATE` without `WHERE` changes every row.
- Use `1.10`, not `10/100`: with integer division `10/100` is 0 in several databases.
- Round to the column's scale if needed: `ROUND(salary * 1.10, 2)`.
- `= (subquery)` errors if two departments are called "Sales"; use `IN` if that can happen.

## What does COUNT(*) return for a cross join of two tables?

```sql
SELECT COUNT(*) FROM employee CROSS JOIN department;   -- 9 * 4 = 36
SELECT COUNT(*) FROM employee, department;             -- same: comma join with no condition
```

A cross join returns **rows(A) × rows(B)**. Follow-up traps:

- If either table is **empty**, the result is **0**, not the size of the other table.
- `SELECT COUNT(*) FROM employee e LEFT JOIN department d ON 1 = 1` is also 36, but if `department` were empty it would return **9**, because a left join keeps every left row.
- A join with duplicate keys multiplies too: joining 3 rows with key X to 4 rows with key X gives 12 rows. This is why `SUM` after a one-to-many join often double counts.

## Why does NOT IN return no rows when the subquery contains a NULL?

```sql
-- Departments with no employees: expected Marketing, actual result: no rows
SELECT name
FROM department
WHERE id NOT IN (SELECT dept_id FROM employee);    -- Leo's dept_id is NULL
```

`x NOT IN (1, 2, NULL)` means `x <> 1 AND x <> 2 AND x <> NULL`. `x <> NULL` is **UNKNOWN**, so the whole condition can never be TRUE: it is FALSE or UNKNOWN for every row, and `WHERE` keeps only TRUE rows.

Fixes:

```sql
-- 1. NOT EXISTS: not affected by NULLs (preferred)
SELECT d.name
FROM department d
WHERE NOT EXISTS (SELECT 1 FROM employee e WHERE e.dept_id = d.id);

-- 2. Filter the NULLs out of the subquery
SELECT name
FROM department
WHERE id NOT IN (SELECT dept_id FROM employee WHERE dept_id IS NOT NULL);
```

Both return Marketing. `IN` (without `NOT`) is safe: a NULL in the list simply never matches.

## What is the difference between putting a condition in ON and in WHERE with a LEFT JOIN?

Task: list every department with its employees who earn more than 100000.

```sql
-- Condition in ON: filter the right table BEFORE joining; all departments stay
SELECT d.name AS dept, e.name AS employee
FROM department d
LEFT JOIN employee e
       ON e.dept_id = d.id
      AND e.salary > 100000;
```

7 rows: Engineering (Asha, Ravi, Meera), Sales (Priya, Karan), `HR | NULL`, `Marketing | NULL`.

```sql
-- Condition in WHERE: filter AFTER joining; departments without a match vanish
SELECT d.name AS dept, e.name AS employee
FROM department d
LEFT JOIN employee e ON e.dept_id = d.id
WHERE e.salary > 100000;
```

5 rows: HR and Marketing are gone. For them `e.salary` is NULL, `NULL > 100000` is UNKNOWN, and the `WHERE` removes the row. The left join has silently become an **inner join**.

Rule: conditions on the **right** (optional) table go in `ON`; conditions on the **left** table go in `WHERE`. The exception is the anti-join pattern `WHERE e.id IS NULL`, which is meant to run after the join. For an `INNER JOIN`, `ON` and `WHERE` give the same result.
