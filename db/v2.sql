USE testhub;

-- Запустить ОДИН раз. Фото профиля и код класса для регистрации учеников
ALTER TABLE users ADD COLUMN avatar MEDIUMTEXT NULL;
ALTER TABLE classes ADD COLUMN invite_code VARCHAR(12) NULL UNIQUE;
UPDATE classes SET invite_code = 'CLASS8A' WHERE id = 1;

-- Материалы для подготовки к тестам
CREATE TABLE materials (
  id INT AUTO_INCREMENT PRIMARY KEY,
  teacher_id INT NOT NULL,
  test_id INT NULL,
  title VARCHAR(200) NOT NULL,
  kind ENUM('link','text','file') NOT NULL,
  content LONGTEXT NOT NULL,
  filename VARCHAR(255) NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE SET NULL
);
