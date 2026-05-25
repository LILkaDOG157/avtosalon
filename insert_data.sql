-- SQL скрипт для заполнения таблиц автосалона
-- Запустите этот скрипт после применения миграций Django

-- Очистка существующих данных (опционально, раскомментируйте при необходимости)
-- TRUNCATE TABLE salon_sale CASCADE;
-- TRUNCATE TABLE salon_car CASCADE;
-- TRUNCATE TABLE salon_client CASCADE;
-- TRUNCATE TABLE salon_manufacturer CASCADE;
-- ALTER SEQUENCE salon_manufacturer_id_seq RESTART WITH 1;
-- ALTER SEQUENCE salon_car_id_seq RESTART WITH 1;
-- ALTER SEQUENCE salon_client_id_seq RESTART WITH 1;
-- ALTER SEQUENCE salon_sale_id_seq RESTART WITH 1;

-- Вставка производителей (Manufacturers)
INSERT INTO salon_manufacturer (id, name, country) VALUES
(1, 'Toyota', 'Япония'),
(2, 'BMW', 'Германия'),
(3, 'Mercedes-Benz', 'Германия'),
(4, 'Audi', 'Германия'),
(5, 'Volkswagen', 'Германия'),
(6, 'Ford', 'США'),
(7, 'Honda', 'Япония'),
(8, 'Hyundai', 'Южная Корея'),
(9, 'Volvo', 'Швеция'),
(10, 'Tesla', 'США')
ON CONFLICT (id) DO NOTHING;

-- Сброс последовательности для производителей
SELECT setval('salon_manufacturer_id_seq', COALESCE((SELECT MAX(id) FROM salon_manufacturer), 1), true);

-- Вставка клиентов (Clients)
INSERT INTO salon_client (id, first_name, last_name, email, phone, address, created_at) VALUES
(1, 'Иван', 'Петров', 'ivan.petrov@email.com', '+7 (900) 123-45-67', 'г. Москва, ул. Ленина, д. 10, кв. 5', NOW()),
(2, 'Мария', 'Сидорова', 'maria.sidorova@email.com', '+7 (900) 234-56-78', 'г. Санкт-Петербург, пр. Невский, д. 25', NOW()),
(3, 'Александр', 'Кузнецов', 'alex.kuznetsov@email.com', '+7 (900) 345-67-89', 'г. Новосибирск, ул. Красный проспект, д. 15', NOW()),
(4, 'Елена', 'Волкова', 'elena.volkova@email.com', '+7 (900) 456-78-90', 'г. Екатеринбург, ул. Мира, д. 8, кв. 12', NOW()),
(5, 'Дмитрий', 'Новиков', 'dmitry.novikov@email.com', '+7 (900) 567-89-01', 'г. Казань, ул. Баумана, д. 30', NOW()),
(6, 'Ольга', 'Морозова', 'olga.morozova@email.com', '+7 (900) 678-90-12', 'г. Нижний Новгород, ул. Покровка, д. 7', NOW()),
(7, 'Сергей', 'Павлов', 'sergey.pavlov@email.com', '+7 (900) 789-01-23', 'г. Челябинск, пр. Ленина, д. 50', NOW()),
(8, 'Анна', 'Соколова', 'anna.sokolova@email.com', '+7 (900) 890-12-34', 'г. Самара, ул. Московское шоссе, д. 18', NOW()),
(9, 'Андрей', 'Лебедев', 'andrey.lebedev@email.com', '+7 (900) 901-23-45', 'г. Омск, ул. Ленина, д. 22, кв. 9', NOW()),
(10, 'Татьяна', 'Козлова', 'tatyana.kozlova@email.com', '+7 (900) 012-34-56', 'г. Ростов-на-Дону, ул. Большая Садовая, д. 45', NOW())
ON CONFLICT (id) DO NOTHING;

-- Сброс последовательности для клиентов
SELECT setval('salon_client_id_seq', COALESCE((SELECT MAX(id) FROM salon_client), 1), true);

-- Вставка автомобилей (Cars)
INSERT INTO salon_car (id, manufacturer_id, model, year, color, mileage, fuel_type, transmission, engine_volume, price, status, description, created_at, updated_at) VALUES
(1, 1, 'Camry', 2022, 'Белый', 15000, 'petrol', 'automatic', 2.50, 2500000.00, 'available', 'Просторный седан с отличной экономичностью и надежностью. Полностью обслужен.', NOW(), NOW()),
(2, 1, 'RAV4', 2023, 'Серый', 5000, 'hybrid', 'automatic', 2.50, 3200000.00, 'available', 'Компактный кроссовер с гибридным двигателем. Низкий расход топлива.', NOW(), NOW()),
(3, 2, 'X5', 2021, 'Черный', 45000, 'petrol', 'automatic', 3.00, 5500000.00, 'sold', 'Премиальный внедорожник. Все опции. Отличное состояние.', NOW(), NOW()),
(4, 2, '3 Series', 2023, 'Синий', 8000, 'petrol', 'automatic', 2.00, 3800000.00, 'available', 'Спортивный седан с мощным двигателем. Пакет M Sport.', NOW(), NOW()),
(5, 3, 'E-Class', 2022, 'Серебристый', 25000, 'diesel', 'automatic', 2.00, 4800000.00, 'available', 'Бизнес-класс с отличной отделкой салона. Адаптивный круиз-контроль.', NOW(), NOW()),
(6, 3, 'GLE', 2023, 'Белый', 12000, 'petrol', 'automatic', 3.00, 6200000.00, 'reserved', 'Вместительный внедорожник. Панорамная крыша. AMG пакет.', NOW(), NOW()),
(7, 4, 'A4', 2022, 'Красный', 30000, 'petrol', 'automatic', 2.00, 3500000.00, 'available', 'Премиальный седан. Quattro полный привод. Отличная динамика.', NOW(), NOW()),
(8, 4, 'Q7', 2021, 'Черный', 55000, 'diesel', 'automatic', 3.00, 4500000.00, 'sold', 'Большой семиместный внедорожник. Все системы безопасности.', NOW(), NOW()),
(9, 5, 'Passat', 2023, 'Серый', 10000, 'petrol', 'automatic', 2.00, 2800000.00, 'available', 'Просторный семейный седан. Экономичный двигатель. Большой багажник.', NOW(), NOW()),
(10, 5, 'Tiguan', 2022, 'Белый', 20000, 'petrol', 'automatic', 2.00, 2900000.00, 'available', 'Компактный кроссовер. Полный привод. Отличная проходимость.', NOW(), NOW()),
(11, 6, 'Focus', 2021, 'Синий', 40000, 'petrol', 'manual', 1.60, 1500000.00, 'available', 'Надежный хэтчбек. Механическая коробка передач. Низкий расход.', NOW(), NOW()),
(12, 6, 'Explorer', 2022, 'Черный', 25000, 'petrol', 'automatic', 3.50, 4200000.00, 'available', 'Большой внедорожник для всей семьи. Семиместный салон.', NOW(), NOW()),
(13, 7, 'Civic', 2023, 'Оранжевый', 5000, 'petrol', 'cvt', 1.50, 2200000.00, 'available', 'Спортивный седан. Вариатор. Экономичный расход. Современный дизайн.', NOW(), NOW()),
(14, 7, 'CR-V', 2022, 'Серебристый', 18000, 'hybrid', 'automatic', 2.00, 3300000.00, 'available', 'Гибридный кроссовер. Просторный салон. Отличная безопасность.', NOW(), NOW()),
(15, 8, 'Solaris', 2023, 'Белый', 8000, 'petrol', 'automatic', 1.60, 1800000.00, 'available', 'Компактный седан. Надежный двигатель. Низкая цена обслуживания.', NOW(), NOW()),
(16, 8, 'Tucson', 2022, 'Серый', 22000, 'petrol', 'automatic', 2.00, 2600000.00, 'available', 'Стильный кроссовер. Большой багажник. Современные технологии.', NOW(), NOW()),
(17, 9, 'XC60', 2021, 'Синий', 35000, 'diesel', 'automatic', 2.40, 3800000.00, 'sold', 'Премиальный кроссовер. Отличная безопасность. Качественная сборка.', NOW(), NOW()),
(18, 9, 'XC90', 2023, 'Белый', 15000, 'hybrid', 'automatic', 2.00, 5500000.00, 'available', 'Флагманский внедорожник. Гибридная версия. Премиум салон.', NOW(), NOW()),
(19, 10, 'Model 3', 2023, 'Белый', 12000, 'electric', 'automatic', 0.00, 4500000.00, 'available', 'Электрический седан. Автопилот. Быстрая зарядка. Современные технологии.', NOW(), NOW()),
(20, 10, 'Model Y', 2022, 'Черный', 20000, 'electric', 'automatic', 0.00, 5200000.00, 'available', 'Электрический кроссовер. Просторный салон. Дальность хода 500+ км.', NOW(), NOW()),
(21, 1, 'Land Cruiser', 2020, 'Бежевый', 80000, 'diesel', 'automatic', 4.50, 6800000.00, 'sold', 'Легендарный внедорожник. Высокая проходимость. Надежность.', NOW(), NOW()),
(22, 2, '5 Series', 2022, 'Серебристый', 30000, 'petrol', 'automatic', 2.00, 4200000.00, 'available', 'Бизнес-класс. Комфортный салон. Отличная динамика.', NOW(), NOW()),
(23, 3, 'C-Class', 2023, 'Красный', 7000, 'petrol', 'automatic', 1.50, 3900000.00, 'available', 'Премиальный компактный седан. AMG Line. Спортивная подвеска.', NOW(), NOW()),
(24, 4, 'A6', 2021, 'Черный', 50000, 'diesel', 'automatic', 3.00, 3800000.00, 'sold', 'Бизнес-седан. Quattro. Просторный салон. Все опции.', NOW(), NOW()),
(25, 5, 'Golf', 2023, 'Желтый', 6000, 'petrol', 'manual', 1.40, 2100000.00, 'available', 'Компактный хэтчбек. Механика. Экономичный расход. Молодежный дизайн.', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- Сброс последовательности для автомобилей
SELECT setval('salon_car_id_seq', COALESCE((SELECT MAX(id) FROM salon_car), 1), true);

-- Вставка продаж (Sales)
-- Примечание: автомобили с id 3, 8, 17, 21, 24 уже проданы, поэтому создаем для них продажи
INSERT INTO salon_sale (id, car_id, client_id, sale_price, sale_date, notes, created_at) VALUES
(1, 3, 1, 5450000.00, '2023-05-15', 'Продано со скидкой. Клиент доволен. Торг уместен.', NOW()),
(2, 8, 2, 4450000.00, '2023-07-22', 'Продажа состоялась. Автомобиль передан в хорошем состоянии.', NOW()),
(3, 17, 3, 3750000.00, '2023-09-10', 'Клиент приобрел автомобиль для семьи. Дополнительная гарантия.', NOW()),
(4, 21, 4, 6700000.00, '2023-11-05', 'Продажа премиального внедорожника. Клиент очень доволен.', NOW()),
(5, 24, 5, 3750000.00, '2023-12-18', 'Быстрая продажа. Все документы оформлены.', NOW())
ON CONFLICT (id) DO NOTHING;

-- Сброс последовательности для продаж
SELECT setval('salon_sale_id_seq', COALESCE((SELECT MAX(id) FROM salon_sale), 1), true);

-- Проверка вставленных данных
SELECT 'Производители:' as info;
SELECT COUNT(*) as count FROM salon_manufacturer;

SELECT 'Автомобили:' as info;
SELECT COUNT(*) as count FROM salon_car;

SELECT 'Клиенты:' as info;
SELECT COUNT(*) as count FROM salon_client;

SELECT 'Продажи:' as info;
SELECT COUNT(*) as count FROM salon_sale;

SELECT 'Статистика по статусам автомобилей:' as info;
SELECT status, COUNT(*) as count FROM salon_car GROUP BY status;
