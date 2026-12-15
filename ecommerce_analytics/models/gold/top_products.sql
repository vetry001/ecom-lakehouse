{{ config(materialized='table') }}

SELECT
    o.product_id,
    pr.product_name,
    SUM(o.quantity) AS units_sold,
    SUM(o.amount) AS revenue

FROM {{ source('silver', 'orders') }} o

JOIN {{ source('silver', 'payments') }} p
    ON o.order_id = p.order_id

JOIN {{ source('silver', 'products') }} pr
    ON o.product_id = pr.product_id

WHERE p.payment_status = 'success'

GROUP BY
    o.product_id,
    pr.product_name