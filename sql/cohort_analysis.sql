
-- RETAILIQ: CUSTOMER COHORT RETENTION ANALYSIS

WITH customer_months AS (
    SELECT DISTINCT
        CustomerID,
        strftime('%Y-%m', InvoiceDate) AS PurchaseMonth
    FROM transactions
    WHERE CustomerID IS NOT NULL
      AND InvoiceDate IS NOT NULL
      AND Quantity > 0
      AND TotalSales > 0
),

first_purchase AS (
    SELECT
        CustomerID,
        MIN(PurchaseMonth) AS CohortMonth
    FROM customer_months
    GROUP BY CustomerID
),

cohort_activity AS (
    SELECT
        cm.CustomerID,
        fp.CohortMonth,
        cm.PurchaseMonth,

        (
            CAST(substr(cm.PurchaseMonth, 1, 4) AS INTEGER)
            - CAST(substr(fp.CohortMonth, 1, 4) AS INTEGER)
        ) * 12
        +
        (
            CAST(substr(cm.PurchaseMonth, 6, 2) AS INTEGER)
            - CAST(substr(fp.CohortMonth, 6, 2) AS INTEGER)
        ) AS CohortIndex

    FROM customer_months cm
    JOIN first_purchase fp
        ON cm.CustomerID = fp.CustomerID
),

cohort_size AS (
    SELECT
        CohortMonth,
        COUNT(DISTINCT CustomerID) AS CohortCustomers
    FROM first_purchase
    GROUP BY CohortMonth
),

retention AS (
    SELECT
        CohortMonth,
        CohortIndex,
        COUNT(DISTINCT CustomerID) AS ActiveCustomers
    FROM cohort_activity
    GROUP BY CohortMonth, CohortIndex
)

SELECT
    r.CohortMonth,
    r.CohortIndex,
    r.ActiveCustomers,
    cs.CohortCustomers,
    ROUND(
        100.0 * r.ActiveCustomers / cs.CohortCustomers,
        2
    ) AS RetentionPercentage
FROM retention r
JOIN cohort_size cs
    ON r.CohortMonth = cs.CohortMonth
ORDER BY r.CohortMonth, r.CohortIndex;
