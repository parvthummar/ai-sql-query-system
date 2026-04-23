-- sample_db.sql
-- Run this to create a demo school database for testing.
-- mysql -u root -p < sample_db.sql

CREATE DATABASE IF NOT EXISTS school_db;
USE school_db;

-- ── Tables ────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS departments (
    id         INT          AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS teachers (
    id            INT          AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    department_id INT,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS courses (
    id          INT          AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    teacher_id  INT,
    department_id INT,
    FOREIGN KEY (teacher_id)   REFERENCES teachers(id),
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS students (
    id         INT          AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(150) UNIQUE,
    dept_id    INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS enrollments (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id  INT NOT NULL,
    grade      DECIMAL(5,2),      -- 0–100
    semester   VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id)  REFERENCES courses(id)
);

-- ── Seed data ─────────────────────────────────────────────────────────────

INSERT INTO departments (name) VALUES
    ('Computer Science'), ('Mathematics'), ('Physics'), ('English');

INSERT INTO teachers (name, department_id) VALUES
    ('Dr. Sharma',  1),
    ('Prof. Mehta', 2),
    ('Dr. Iyer',    3),
    ('Ms. Kapoor',  4);

INSERT INTO courses (name, teacher_id, department_id) VALUES
    ('Data Structures',       1, 1),
    ('Algorithms',            1, 1),
    ('Linear Algebra',        2, 2),
    ('Calculus',              2, 2),
    ('Quantum Mechanics',     3, 3),
    ('Technical Writing',     4, 4);

INSERT INTO students (name, email, dept_id) VALUES
    ('Arjun Patel',   'arjun@example.com',   1),
    ('Priya Shah',    'priya@example.com',    1),
    ('Rahul Gupta',   'rahul@example.com',    2),
    ('Sneha Verma',   'sneha@example.com',    2),
    ('Vikram Nair',   'vikram@example.com',   3),
    ('Anjali Menon',  'anjali@example.com',   4);

INSERT INTO enrollments (student_id, course_id, grade, semester) VALUES
    (1, 1, 88.5, '2024-Odd'), (1, 2, 76.0, '2024-Odd'),
    (1, 3, 91.0, '2024-Odd'), (2, 1, 95.0, '2024-Odd'),
    (2, 2, 82.5, '2024-Odd'), (3, 3, 70.0, '2024-Odd'),
    (3, 4, 65.5, '2024-Odd'), (4, 3, 88.0, '2024-Odd'),
    (4, 4, 93.5, '2024-Odd'), (5, 5, 79.0, '2024-Odd'),
    (6, 6, 85.0, '2024-Odd'), (1, 4, 55.0, '2024-Odd'),
    (2, 6, 72.0, '2024-Odd');