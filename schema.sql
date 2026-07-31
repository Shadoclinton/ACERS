CREATE DATABASE IF NOT EXISTS acers_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE acers_db;

CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    matric_number VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(150),
    password_hash VARCHAR(255) NOT NULL,
    department VARCHAR(100),
    level VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_title VARCHAR(200) NOT NULL,
    department VARCHAR(100),
    semester VARCHAR(20),
    academic_year VARCHAR(10),
    instructor_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE KEY unique_enrollment (student_id, course_id)
);

CREATE TABLE responses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    q1_score TINYINT NOT NULL CHECK (q1_score BETWEEN 1 AND 5),
    q2_score TINYINT NOT NULL CHECK (q2_score BETWEEN 1 AND 5),
    q3_score TINYINT NOT NULL CHECK (q3_score BETWEEN 1 AND 5),
    q4_score TINYINT NOT NULL CHECK (q4_score BETWEEN 1 AND 5),
    q5_score TINYINT NOT NULL CHECK (q5_score BETWEEN 1 AND 5),
    q6_score TINYINT NOT NULL CHECK (q6_score BETWEEN 1 AND 5),
    q7_score TINYINT NOT NULL CHECK (q7_score BETWEEN 1 AND 5),
    q8_score TINYINT NOT NULL CHECK (q8_score BETWEEN 1 AND 5),
    overall_score DECIMAL(4,2) GENERATED ALWAYS AS (
        (q1_score + q2_score + q3_score + q4_score + q5_score + q6_score + q7_score + q8_score) / 8.0
    ) STORED,
    comment TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE KEY one_submission (student_id, course_id)
);

INSERT INTO admins (name, email, password_hash) VALUES
('System Administrator', 'admin@acers.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiLXCJFu.LMi');
