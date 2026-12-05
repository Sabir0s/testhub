USE testhub;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  role ENUM('teacher','student') NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,   -- у ученика может быть логин, например ivan.petrov
  password_hash VARCHAR(255) NOT NULL,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  class_id INT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE classes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(20) NOT NULL,            -- 8 «А»
  school VARCHAR(100),                  -- Школа № 128
  teacher_id INT NOT NULL,
  FOREIGN KEY (teacher_id) REFERENCES users(id)
);

ALTER TABLE users
  ADD FOREIGN KEY (class_id) REFERENCES classes(id);

CREATE TABLE tests (
  id INT AUTO_INCREMENT PRIMARY KEY,
  teacher_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,          -- Квадратные уравнения
  subject VARCHAR(100),                 -- Алгебра
  grade VARCHAR(20),                    -- 8 класс
  description TEXT,
  time_limit_min INT DEFAULT 20,
  max_attempts INT DEFAULT 1,
  show_result VARCHAR(30) DEFAULT 'immediately',
  status ENUM('draft','active','finished') DEFAULT 'draft',
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (teacher_id) REFERENCES users(id)
);

CREATE TABLE questions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  test_id INT NOT NULL,
  position INT NOT NULL,                -- номер вопроса
  text TEXT NOT NULL,
  points INT DEFAULT 1,
  explanation TEXT,                     -- пояснение для разбора
  FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE CASCADE
);

CREATE TABLE answer_options (
  id INT AUTO_INCREMENT PRIMARY KEY,
  question_id INT NOT NULL,
  text VARCHAR(255) NOT NULL,
  is_correct BOOLEAN DEFAULT FALSE,
  FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

CREATE TABLE sessions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  test_id INT NOT NULL,
  class_id INT NOT NULL,
  join_code CHAR(6) NOT NULL UNIQUE,    -- 482916
  starts_at DATETIME,
  ends_at DATETIME,
  status ENUM('scheduled','running','finished') DEFAULT 'scheduled',
  FOREIGN KEY (test_id) REFERENCES tests(id),
  FOREIGN KEY (class_id) REFERENCES classes(id)
);

CREATE TABLE attempts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  session_id INT NOT NULL,
  student_id INT NOT NULL,
  started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  finished_at DATETIME NULL,
  score INT NULL,
  UNIQUE (session_id, student_id),
  FOREIGN KEY (session_id) REFERENCES sessions(id),
  FOREIGN KEY (student_id) REFERENCES users(id)
);

CREATE TABLE attempt_answers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  attempt_id INT NOT NULL,
  question_id INT NOT NULL,
  option_id INT NULL,
  UNIQUE (attempt_id, question_id),
  FOREIGN KEY (attempt_id) REFERENCES attempts(id) ON DELETE CASCADE,
  FOREIGN KEY (question_id) REFERENCES questions(id),
  FOREIGN KEY (option_id) REFERENCES answer_options(id)
);