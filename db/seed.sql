USE testhub;

-- Учитель
INSERT INTO users (role, email, password_hash, first_name, last_name)
VALUES ('teacher', 'anna@school.ru', 'teacher123', 'Анна', 'Смирнова');

-- Класс
INSERT INTO classes (name, school, teacher_id)
VALUES ('8 «А»', 'Школа № 128', 1);

-- Ученики
INSERT INTO users (role, email, password_hash, first_name, last_name, class_id) VALUES
('student', 'ivan.petrov',   'student123', 'Иван',   'Петров',   1),
('student', 'maria.kuznetsova', 'student123', 'Мария', 'Кузнецова', 1),
('student', 'artem.sokolov', 'student123', 'Артём',  'Соколов',  1);

-- Тест
INSERT INTO tests (teacher_id, title, subject, grade, description, time_limit_min, max_attempts, status)
VALUES (1, 'Квадратные уравнения', 'Алгебра', '8 класс',
 'Проверим, как вы освоили решение квадратных уравнений: корни, дискриминант и теорему Виета.',
 20, 1, 'active');

-- Вопрос 1
INSERT INTO questions (test_id, position, text, points)
VALUES (1, 1, 'Найдите корни уравнения x² − 5x + 6 = 0', 1);
INSERT INTO answer_options (question_id, text, is_correct) VALUES
(1, 'x = 2 и x = 3', TRUE),
(1, 'x = −2 и x = −3', FALSE),
(1, 'x = 1 и x = 6', FALSE),
(1, 'Корней нет', FALSE);

-- Вопрос 2
INSERT INTO questions (test_id, position, text, points, explanation)
VALUES (1, 2, 'Сколько корней у уравнения, если D < 0?', 1,
 'При D < 0 квадратное уравнение не имеет действительных корней.');
INSERT INTO answer_options (question_id, text, is_correct) VALUES
(2, 'Два корня', FALSE),
(2, 'Один корень', FALSE),
(2, 'Нет корней', TRUE);

-- Запущенный сеанс с кодом
INSERT INTO sessions (test_id, class_id, join_code, starts_at, ends_at, status)
VALUES (1, 1, '482916', NOW(), DATE_ADD(NOW(), INTERVAL 1 HOUR), 'running');