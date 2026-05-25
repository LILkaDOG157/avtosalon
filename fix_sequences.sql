-- SQL скрипт для исправления последовательностей (sequences) в PostgreSQL
-- Используйте этот скрипт если возникают ошибки при добавлении новых записей через админку

-- Исправление последовательностей для всех таблиц
SELECT setval('salon_manufacturer_id_seq', COALESCE((SELECT MAX(id) FROM salon_manufacturer), 1), true);
SELECT setval('salon_car_id_seq', COALESCE((SELECT MAX(id) FROM salon_car), 1), true);
SELECT setval('salon_client_id_seq', COALESCE((SELECT MAX(id) FROM salon_client), 1), true);
SELECT setval('salon_sale_id_seq', COALESCE((SELECT MAX(id) FROM salon_sale), 1), true);
SELECT setval('salon_secretlink_id_seq', COALESCE((SELECT MAX(id) FROM salon_secretlink), 1), true);
SELECT setval('salon_video_id_seq', COALESCE((SELECT MAX(id) FROM salon_video), 1), true);
SELECT setval('salon_sitesettings_id_seq', COALESCE((SELECT MAX(id) FROM salon_sitesettings), 1), true);

-- Проверка текущих значений последовательностей
SELECT 'salon_manufacturer_id_seq' as sequence_name, last_value FROM salon_manufacturer_id_seq
UNION ALL
SELECT 'salon_car_id_seq', last_value FROM salon_car_id_seq
UNION ALL
SELECT 'salon_client_id_seq', last_value FROM salon_client_id_seq
UNION ALL
SELECT 'salon_sale_id_seq', last_value FROM salon_sale_id_seq
UNION ALL
SELECT 'salon_secretlink_id_seq', last_value FROM salon_secretlink_id_seq
UNION ALL
SELECT 'salon_video_id_seq', last_value FROM salon_video_id_seq
UNION ALL
SELECT 'salon_sitesettings_id_seq', last_value FROM salon_sitesettings_id_seq;
