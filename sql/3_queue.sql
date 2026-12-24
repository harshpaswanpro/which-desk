-- One card per customer matter. A customer who writes again about the same thing joins the first card.
CREATE OR REPLACE VIEW desk_queue AS
WITH m AS (
  SELECT c.*, d.desk, d.sure, d.person,
         lag(c.day) OVER (PARTITION BY c.order_id, d.desk ORDER BY c.day, c.id) AS before
  FROM clean_messages c JOIN desk_choice d USING (id)
)
SELECT *, (before IS NOT NULL AND day - before <= %(repeat_days)s) AS is_repeat FROM m;
