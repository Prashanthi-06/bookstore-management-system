-- ============================================================
-- Bookstore Management System — MySQL Schema
-- Task ID: PY-EC-003 | Data Alcott Systems
--
-- This file documents the schema that Django's `migrate` command
-- will create from books/models.py. Prefer generating the real
-- migrations (see README.md) — this file is provided as the
-- required database dump / reference for the submission checklist
-- and for reviewers who want to inspect the schema without running
-- the project.
-- ============================================================

CREATE DATABASE IF NOT EXISTS bookstore_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bookstore_db;

-- Django's own auth tables (created automatically by `migrate`) are
-- summarized here for reference; do not create these manually.
-- auth_user(id, username, password, email, first_name, last_name,
--           is_staff, is_active, is_superuser, date_joined, last_login)

CREATE TABLE IF NOT EXISTS books_author (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    bio LONGTEXT NOT NULL,
    image VARCHAR(100),
    birth_date DATE,
    death_date DATE,
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS books_genre (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description LONGTEXT NOT NULL,
    created_at DATETIME(6) NOT NULL
);

CREATE TABLE IF NOT EXISTS books_book (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(300) NOT NULL,
    slug VARCHAR(320) NOT NULL UNIQUE,
    author_id BIGINT NOT NULL,
    genre_id BIGINT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    description LONGTEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    discount_price DECIMAL(10, 2),
    stock INT NOT NULL DEFAULT 0,
    low_stock_threshold INT NOT NULL DEFAULT 5,
    pages INT NOT NULL DEFAULT 0,
    publisher VARCHAR(200) NOT NULL,
    publication_date DATE,
    image VARCHAR(100),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_featured BOOLEAN NOT NULL DEFAULT FALSE,
    is_bestseller BOOLEAN NOT NULL DEFAULT FALSE,
    average_rating DECIMAL(3, 2) NOT NULL DEFAULT 0,
    total_reviews INT NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_book_author FOREIGN KEY (author_id) REFERENCES books_author(id) ON DELETE CASCADE,
    CONSTRAINT fk_book_genre FOREIGN KEY (genre_id) REFERENCES books_genre(id) ON DELETE CASCADE,
    INDEX idx_book_title (title),
    INDEX idx_book_active_featured (is_active, is_featured)
);

CREATE TABLE IF NOT EXISTS books_review (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    book_id BIGINT NOT NULL,
    user_id INT NOT NULL,
    rating SMALLINT NOT NULL,
    comment LONGTEXT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_review_book FOREIGN KEY (book_id) REFERENCES books_book(id) ON DELETE CASCADE,
    CONSTRAINT fk_review_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_review_book_user (book_id, user_id)
);

CREATE TABLE IF NOT EXISTS books_cart (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS books_cartitem (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    cart_id BIGINT NOT NULL,
    book_id BIGINT NOT NULL,
    quantity INT UNSIGNED NOT NULL DEFAULT 1,
    added_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_cartitem_cart FOREIGN KEY (cart_id) REFERENCES books_cart(id) ON DELETE CASCADE,
    CONSTRAINT fk_cartitem_book FOREIGN KEY (book_id) REFERENCES books_book(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_cart_book (cart_id, book_id)
);

CREATE TABLE IF NOT EXISTS books_order (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    order_id VARCHAR(50) NOT NULL UNIQUE,
    total_amount DECIMAL(10, 2) NOT NULL,
    shipping_name VARCHAR(200) NOT NULL,
    shipping_phone VARCHAR(20) NOT NULL,
    shipping_address LONGTEXT NOT NULL,
    shipping_city VARCHAR(100) NOT NULL,
    shipping_state VARCHAR(100) NOT NULL,
    shipping_pincode VARCHAR(12) NOT NULL,
    payment_method VARCHAR(20) NOT NULL DEFAULT 'cod',
    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    order_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    notes LONGTEXT NOT NULL,
    created_at DATETIME(6) NOT NULL,
    updated_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_order_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS books_orderitem (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    book_id BIGINT,
    book_title VARCHAR(300) NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    CONSTRAINT fk_orderitem_order FOREIGN KEY (order_id) REFERENCES books_order(id) ON DELETE CASCADE,
    CONSTRAINT fk_orderitem_book FOREIGN KEY (book_id) REFERENCES books_book(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS books_wishlist (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    book_id BIGINT NOT NULL,
    added_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_wishlist_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE,
    CONSTRAINT fk_wishlist_book FOREIGN KEY (book_id) REFERENCES books_book(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_wishlist_user_book (user_id, book_id)
);

CREATE TABLE IF NOT EXISTS accounts_profile (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    address LONGTEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(12) NOT NULL,
    avatar VARCHAR(100),
    created_at DATETIME(6) NOT NULL,
    CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

-- ============================================================
-- To generate the REAL migration-driven schema (recommended):
--   python manage.py makemigrations
--   python manage.py migrate
--   mysqldump -u bookstore_user -p bookstore_db > database.sql
-- ============================================================
