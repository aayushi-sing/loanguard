-- Overall default rate
SELECT 'all' AS group_value,
       COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards;

-- Default rate by EDUCATION
SELECT EDUCATION AS group_value,
       COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards
GROUP BY EDUCATION
ORDER BY EDUCATION;

-- Default rate by MARRIAGE
SELECT MARRIAGE AS group_value,
       COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards
GROUP BY MARRIAGE
ORDER BY MARRIAGE;

-- Default rate by AGE band
SELECT CASE
           WHEN AGE < 30 THEN 'under 30'
           WHEN AGE < 40 THEN '30-39'
           WHEN AGE < 50 THEN '40-49'
           WHEN AGE < 60 THEN '50-59'
           ELSE '60+'
       END AS group_value,
       COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards
GROUP BY group_value
ORDER BY MIN(AGE);

-- Default rate by PAY_0 value
SELECT PAY_0 AS group_value,
       COUNT(*) AS accounts,
       SUM("default payment next month") AS defaults,
       AVG("default payment next month") AS default_rate
FROM credit_cards
GROUP BY PAY_0
ORDER BY PAY_0;

-- Average BILL_AMT1 and PAY_AMT1 by default outcome
SELECT "default payment next month" AS group_value,
       COUNT(*) AS accounts,
       AVG(BILL_AMT1) AS avg_bill_amt1,
       AVG(PAY_AMT1) AS avg_pay_amt1
FROM credit_cards
GROUP BY "default payment next month"
ORDER BY "default payment next month";
