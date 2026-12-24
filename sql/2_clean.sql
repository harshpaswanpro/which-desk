-- '#FR-10234', 'fr10234' and 'Order 10234' are the same order.
CREATE OR REPLACE VIEW clean_messages AS
SELECT id, channel, day, body, product, nullif(size, '')::int AS size,
       substring(order_text FROM '(\d{5,})')::int AS order_id
FROM raw_messages;
