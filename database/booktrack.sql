CREATE DATABASE IF NOT EXISTS booktrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE booktrack;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user','admin') NOT NULL DEFAULT 'user',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    genre VARCHAR(100) NOT NULL,
    total_pages INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (total_pages > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS clubs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_by INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_clubs_creator FOREIGN KEY (created_by)
        REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS club_members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    user_id INT NOT NULL,
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_club_member UNIQUE (club_id,user_id),
    CONSTRAINT fk_member_club FOREIGN KEY (club_id) REFERENCES clubs(id) ON DELETE CASCADE,
    CONSTRAINT fk_member_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reading_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    book_id INT NOT NULL,
    pages_read INT NOT NULL DEFAULT 0,
    status ENUM('not_started','reading','completed') NOT NULL DEFAULT 'not_started',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_user_book UNIQUE (user_id,book_id),
    CONSTRAINT fk_record_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_record_book FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
    CHECK (pages_read >= 0)
) ENGINE=InnoDB;

-- The upper page-count limit depends on another table and is enforced by
-- Flask inside transactions, including when a book's page count is modified.

-- Local classroom demo. Run after schema.sql. Existing data is left untouched.
USE booktrack;
SET NAMES utf8mb4;
START TRANSACTION;
SET @load_demo = (NOT EXISTS (SELECT 1 FROM users) AND NOT EXISTS (SELECT 1 FROM books)
 AND NOT EXISTS (SELECT 1 FROM clubs) AND NOT EXISTS (SELECT 1 FROM club_members)
 AND NOT EXISTS (SELECT 1 FROM reading_records));
INSERT INTO users (id,name,email,password_hash,role) SELECT 1, 'Admin', 'admin@example.test', '$2b$12$pclxrV2pwdEX932OJLxFv.kycJdVM0aohTeB9I2YeHxCmabAXmAti', 'admin' WHERE @load_demo = 1;
INSERT INTO users (id,name,email,password_hash,role) SELECT 2, 'Maya', 'reader@example.test', '$2b$12$HJdMdIn7IZZmWBgYKJPQPOq7/i8iInt.jfIygss1I6GGxvphMo7Yq', 'user' WHERE @load_demo = 1;
INSERT INTO users (id,name,email,password_hash,role) SELECT 3, 'Omar', 'omar@example.test', '$2b$12$hotXBEvugtMZNjqIOm8HnuQVtD/n1aFQ5WYx8gXadoCqnkSDuX2K.', 'user' WHERE @load_demo = 1;
INSERT INTO users (id,name,email,password_hash,role) SELECT 4, 'Lina', 'lina@example.test', '$2b$12$7a7nnpx8jXUWfCRQ6czx/OFB8nk90X1cPJIqkdNdCo2N0ZPD9fTj6', 'user' WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 1, 'The Hobbit', 'J. R. R. Tolkien', 'Fantasy', 310 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 2, 'The Secret Garden', 'Frances Hodgson Burnett', 'Fiction', 288 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 3, 'Pride and Prejudice', 'Jane Austen', 'Romance', 432 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 4, 'Atomic Habits', 'James Clear', 'Self-help', 320 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 5, 'The Night Circus', 'Erin Morgenstern', 'Fantasy', 400 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 6, 'The Thursday Murder Club', 'Richard Osman', 'Mystery', 368 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 7, 'Dune', 'Frank Herbert', 'Science fiction', 688 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 8, 'Frankenstein', 'Mary Shelley', 'Classics', 280 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 9, 'Little Women', 'Louisa May Alcott', 'Classics', 544 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 10, 'Jane Eyre', 'Charlotte Bronte', 'Classics', 532 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 11, 'The Martian', 'Andy Weir', 'Science fiction', 384 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 12, 'The Little Prince', 'Antoine de Saint-Exupery', 'Fiction', 96 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 13, 'A Brief History of Time', 'Stephen Hawking', 'Science', 256 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 14, 'The Adventures of Sherlock Holmes', 'Arthur Conan Doyle', 'Mystery', 320 WHERE @load_demo = 1;
INSERT INTO books (id,title,author,genre,total_pages) SELECT 15, 'The Alchemist', 'Paulo Coelho', 'Fiction', 208 WHERE @load_demo = 1;
INSERT INTO clubs (id,name,description,created_by) SELECT 1, 'Weekend Readers', 'Discuss our favourite books every Saturday.', 2 WHERE @load_demo = 1;
INSERT INTO clubs (id,name,description,created_by) SELECT 2, 'Mystery Shelf', 'Read detective stories and compare clues.', 3 WHERE @load_demo = 1;
INSERT INTO clubs (id,name,description,created_by) SELECT 3, 'Beyond Earth', 'Explore science and science fiction.', 4 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 1, 2 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 1, 3 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 2, 3 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 2, 2 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 2, 4 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 3, 4 WHERE @load_demo = 1;
INSERT INTO club_members (club_id,user_id) SELECT 3, 3 WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 2, 1, 155, 'reading' WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 2, 2, 288, 'completed' WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 2, 3, 0, 'not_started' WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 3, 6, 92, 'reading' WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 4, 7, 344, 'reading' WHERE @load_demo = 1;
INSERT INTO reading_records (user_id,book_id,pages_read,status) SELECT 3, 14, 320, 'completed' WHERE @load_demo = 1;
COMMIT;
