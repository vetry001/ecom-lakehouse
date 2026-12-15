{{ config(materialized='table') }}

SELECT
    DATE(o.order_timestamp) AS order_date,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.amount) AS total_revenue

FROM {{ source('silver', 'orders') }} o

INNER JOIN {{ source('silver', 'payments') }} p
    ON o.order_id = p.order_id

WHERE p.payment_status = 'success'

GROUP BY DATE(o.order_timestamp)