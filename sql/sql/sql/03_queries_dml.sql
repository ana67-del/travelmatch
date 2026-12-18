-- 1. ВЫБОР И СОРТИРОВКА (статический запрос)
SELECT r.req_id AS "№ заявки",
       c1.city_name AS "Откуда",
       c2.city_name AS "Куда",
       r.depart_date AS "Дата выезда",
       r.return_date AS "Дата возврата",
       (r.return_date - r.depart_date) AS "Длительность (дн.)",
       r.travelers_count AS "Чел.",
       COALESCE(r.max_budget, 0) AS "Лимит бюджета",
       r.status AS "Статус"
FROM TripRequests r
JOIN Cities c1 ON r.origin_city_id = c1.city_id
JOIN Cities c2 ON r.dest_city_id = c2.city_id
ORDER BY r.depart_date ASC;

-- 2. ПОИСК И ФИЛЬТРАЦИЯ (динамический параметризованный запрос)
SELECT o.offer_id, o.provider_name, o.transfer_type, o.hotel_name,
       o.meal_plan, o.excursion_info, o.total_cost,
       CASE WHEN o.over_budget THEN 'Превышает лимит' ELSE 'В рамках бюджета' END AS budget_flag
FROM TripOffers o
WHERE o.req_id = :p_req_id
  AND (:p_max_price IS NULL OR o.total_cost <= :p_max_price)
  AND (:p_transfer = 'Все' OR o.transfer_type ILIKE '%' || :p_transfer || '%')
  AND (:p_hide_over_budget = FALSE OR o.over_budget = FALSE)
ORDER BY o.total_cost ASC;

-- 3. ВЫЧИСЛЕНИЯ (динамический запрос)
SELECT r.req_id, o.provider_name,
       o.total_cost AS "Общая стоимость",
       ROUND(o.total_cost / r.travelers_count, 2) AS "Стоимость на 1 чел.",
       (r.max_budget - o.total_cost) AS "Остаток / Перерасход бюджета"
FROM TripRequests r
JOIN TripOffers o ON r.req_id = o.req_id
WHERE r.req_id = :p_req_id;

-- 4. ГРУППИРОВКА С АГРЕГАТНЫМИ ФУНКЦИЯМИ (статический отчет по отделам)
SELECT e.department AS "Подразделение",
       COUNT(DISTINCT r.req_id) AS "Кол-во поездок",
       COUNT(re.emp_id) AS "Человеко-поездок",
       SUM(o.total_cost) AS "Фактические затраты (руб.)",
       ROUND(AVG(o.total_cost), 2) AS "Средний чек поездки (руб.)"
FROM Employees e
JOIN RequestEmployees re ON e.emp_id = re.emp_id
JOIN TripRequests r ON re.req_id = r.req_id
JOIN TripOffers o ON r.selected_offer_id = o.offer_id
GROUP BY e.department
ORDER BY SUM(o.total_cost) DESC;

-- 5. ГРУППИРОВКА И ПОИСК ПО НАПРАВЛЕНИЯМ ЗА ПЕРИОД (динамический запрос)
SELECT c.city_name AS "Город назначения",
       COUNT(r.req_id) AS "Количество туров",
       MIN(o.total_cost) AS "Мин. стоимость",
       MAX(o.total_cost) AS "Макс. стоимость",
       ROUND(AVG(o.total_cost), 2) AS "Средняя стоимость"
FROM TripRequests r
JOIN Cities c ON r.dest_city_id = c.city_id
JOIN TripOffers o ON r.selected_offer_id = o.offer_id
WHERE r.depart_date BETWEEN :p_start AND :p_end
GROUP BY c.city_name
HAVING COUNT(r.req_id) >= 1
ORDER BY COUNT(r.req_id) DESC;
```[cite: 2]
