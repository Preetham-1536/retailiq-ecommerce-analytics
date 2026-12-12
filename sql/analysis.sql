
-- QUERY 1: Business KPIs
SELECT
    ROUND(SUM(TotalSales), 2) AS TotalSales,
    COUNT(DISTINCT InvoiceNo) AS TotalOrders,
    COUNT(DISTINCT CustomerID) AS TotalCustomers,
    ROUND(SUM(TotalSales) /
    COUNT(DISTINCT InvoiceNo), 2) AS AverageOrderValue
FROM transactions;


-- QUERY 2: Monthly Sales
SELECT
    YearMonth,
    ROUND(SUM(TotalSales), 2) AS MonthlySales,
    COUNT(DISTINCT InvoiceNo) AS TotalOrders
FROM transactions
GROUP BY YearMonth
ORDER BY YearMonth;


-- QUERY 3: Top 10 Products
SELECT
    Description AS Product,
    SUM(Quantity) AS UnitsSold,
    ROUND(SUM(TotalSales), 2) AS Sales
FROM transactions
GROUP BY Description
ORDER BY Sales DESC
LIMIT 10;


-- QUERY 4: Top 10 Countries
SELECT
    Country,
    COUNT(DISTINCT CustomerID) AS Customers,
    ROUND(SUM(TotalSales), 2) AS Sales
FROM transactions
GROUP BY Country
ORDER BY Sales DESC
LIMIT 10;


-- QUERY 5: High Value Customers
SELECT
    CustomerID,
    COUNT(DISTINCT InvoiceNo) AS Orders,
    ROUND(SUM(TotalSales), 2) AS CustomerValue
FROM transactions
GROUP BY CustomerID
ORDER BY CustomerValue DESC
LIMIT 10;


-- QUERY 6: Monthly Growth
WITH monthly AS (
    SELECT YearMonth, SUM(TotalSales) AS Sales
    FROM transactions
    GROUP BY YearMonth
),
growth AS (
    SELECT
        YearMonth,
        Sales,
        LAG(Sales) OVER (ORDER BY YearMonth) AS PreviousSales
    FROM monthly
)
SELECT
    YearMonth,
    ROUND(Sales, 2) AS CurrentSales,
    ROUND(PreviousSales, 2) AS PreviousSales,
    ROUND((Sales - PreviousSales) * 100.0 /
    NULLIF(PreviousSales, 0), 2) AS GrowthPercentage
FROM growth
ORDER BY YearMonth;


-- QUERY 7: Repeat Customers
WITH customer_orders AS (
    SELECT
        CustomerID,
        COUNT(DISTINCT InvoiceNo) AS Orders
    FROM transactions
    GROUP BY CustomerID
)
SELECT
    COUNT(*) AS TotalCustomers,
    SUM(CASE WHEN Orders > 1 THEN 1 ELSE 0 END)
        AS RepeatCustomers,
    SUM(CASE WHEN Orders = 1 THEN 1 ELSE 0 END)
        AS OneTimeCustomers,
    ROUND(100.0 * SUM(
        CASE WHEN Orders > 1 THEN 1 ELSE 0 END
    ) / COUNT(*), 2) AS RepeatCustomerRate
FROM customer_orders;


-- QUERY 8: Customer Ranking
WITH customer_sales AS (
    SELECT CustomerID, SUM(TotalSales) AS Sales
    FROM transactions
    GROUP BY CustomerID
)
SELECT
    CustomerID,
    ROUND(Sales, 2) AS TotalSales,
    DENSE_RANK() OVER (ORDER BY Sales DESC) AS CustomerRank
FROM customer_sales
ORDER BY CustomerRank
LIMIT 10;


-- QUERY 9: Cumulative Sales
WITH monthly AS (
    SELECT YearMonth, SUM(TotalSales) AS Sales
    FROM transactions
    GROUP BY YearMonth
)
SELECT
    YearMonth,
    ROUND(Sales, 2) AS MonthlySales,
    ROUND(SUM(Sales) OVER (
        ORDER BY YearMonth
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2) AS CumulativeSales
FROM monthly
ORDER BY YearMonth;


-- QUERY 10: Customer Classification
WITH customer_sales AS (
    SELECT CustomerID, SUM(TotalSales) AS Sales
    FROM transactions
    GROUP BY CustomerID
),
segments AS (
    SELECT
        CustomerID,
        Sales,
        CASE
            WHEN Sales >= 5000 THEN 'High Value'
            WHEN Sales >= 1000 THEN 'Medium Value'
            ELSE 'Low Value'
        END AS CustomerSegment
    FROM customer_sales
)
SELECT
    CustomerSegment,
    COUNT(*) AS Customers,
    ROUND(SUM(Sales), 2) AS TotalSales
FROM segments
GROUP BY CustomerSegment
ORDER BY TotalSales DESC;
