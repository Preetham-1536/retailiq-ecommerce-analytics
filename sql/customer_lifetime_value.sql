-- RETAILIQ: CUSTOMER LIFETIME VALUE ANALYSIS

WITH customer_metrics AS (
    SELECT
        CustomerID,
        COUNT(DISTINCT InvoiceNo) AS TotalOrders,
        ROUND(SUM(TotalSales), 2) AS LifetimeRevenue,
        MIN(DATE(InvoiceDate)) AS FirstPurchaseDate,
        MAX(DATE(InvoiceDate)) AS LastPurchaseDate,
        ROUND(AVG(TotalSales), 2) AS AverageLineValue
    FROM transactions
    WHERE CustomerID IS NOT NULL
      AND TotalSales > 0
    GROUP BY CustomerID
),

customer_lifetime AS (
    SELECT
        *,
        CAST(
            julianday(LastPurchaseDate) -
            julianday(FirstPurchaseDate)
            AS INTEGER
        ) AS CustomerAgeDays
    FROM customer_metrics
)

SELECT
    CustomerID,
    TotalOrders,
    LifetimeRevenue,
    FirstPurchaseDate,
    LastPurchaseDate,
    CustomerAgeDays,
    ROUND(LifetimeRevenue / TotalOrders, 2) AS RevenuePerOrder,
    ROUND(
        LifetimeRevenue /
        CASE
            WHEN CustomerAgeDays < 1 THEN 1
            ELSE CustomerAgeDays
        END,
        2
    ) AS RevenuePerActiveDay
FROM customer_lifetime
ORDER BY LifetimeRevenue DESC;