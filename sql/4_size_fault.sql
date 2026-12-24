-- Which product and size causes far more size messages than its share? One row can point to one bad size chart.
SELECT product, size, count(*) AS size_messages,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS percent
FROM desk_queue
WHERE desk = 'size' AND NOT is_repeat AND size IS NOT NULL
GROUP BY product, size
ORDER BY size_messages DESC
LIMIT 5;
