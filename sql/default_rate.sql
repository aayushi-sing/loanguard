SELECT COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards;
