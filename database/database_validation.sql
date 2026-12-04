-- Verify total test customers
SELECT COUNT(*) AS total_test_customers
FROM public.customers;

-- Verify total orders
SELECT COUNT(*) AS total_orders
FROM public.orders;

-- Validate orders created during the test
SELECT COUNT(*) AS latest_test_orders
FROM public.orders
WHERE created_at >= '2026-12-04 12:17:18'
AND created_at < '2026-12-04 12:22:00';