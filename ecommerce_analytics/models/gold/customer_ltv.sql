{{ config(materialized='table') }}

SELECT
    o.customer_id,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.amount) AS lifetime_value

FROM {{ source('silver', 'orders') }} o

JOIN {{ source('silver', 'payments') }} p
    ON o.order_id = p.order_id

WHERE p.payment_status = 'success'

GROUP BY o.customer_id