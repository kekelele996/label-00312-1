-- WiFi Product Backend Database Schema
-- MySQL 8.0

-- Create database
CREATE DATABASE IF NOT EXISTS wifi_product DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE wifi_product;

-- User table
CREATE TABLE IF NOT EXISTS `user` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `password` VARCHAR(128) NOT NULL,
    `last_login` DATETIME(6) NULL,
    `is_superuser` TINYINT(1) NOT NULL DEFAULT 0,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `email` VARCHAR(100) NULL,
    `phone` VARCHAR(20) NULL,
    `avatar` VARCHAR(500) NULL,
    `status` SMALLINT NOT NULL DEFAULT 1 COMMENT '0:禁用 1:正常',
    `openid` VARCHAR(100) NULL UNIQUE COMMENT '微信OpenID',
    `unionid` VARCHAR(100) NULL COMMENT '微信UnionID',
    `last_login_ip` VARCHAR(45) NULL COMMENT '最后登录IP地址',
    `is_staff` TINYINT(1) NOT NULL DEFAULT 0,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    INDEX `idx_user_username` (`username`),
    INDEX `idx_user_openid` (`openid`),
    INDEX `idx_user_status` (`status`),
    INDEX `idx_user_last_login_ip` (`last_login_ip`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- User profile table
CREATE TABLE IF NOT EXISTS `user_profile` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL UNIQUE,
    `nickname` VARCHAR(50) NULL,
    `gender` SMALLINT NOT NULL DEFAULT 0 COMMENT '0:未知 1:男 2:女',
    `birthday` DATE NULL,
    `address` VARCHAR(200) NULL,
    `bio` TEXT NULL,
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    CONSTRAINT `fk_profile_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户资料表';

-- User login log table (记录用户登录的WiFi/网络信息)
CREATE TABLE IF NOT EXISTS `user_login_log` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL,
    `ip_address` VARCHAR(45) NULL COMMENT '登录IP地址',
    `user_agent` VARCHAR(500) NULL COMMENT '浏览器User-Agent',
    `login_time` DATETIME(6) NOT NULL,
    CONSTRAINT `fk_login_log_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    INDEX `idx_login_log_user` (`user_id`),
    INDEX `idx_login_log_ip` (`ip_address`),
    INDEX `idx_login_log_time` (`login_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户登录日志表';

-- WiFi product table
CREATE TABLE IF NOT EXISTS `wifi_product` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(200) NOT NULL,
    `brand` VARCHAR(100) NOT NULL,
    `model` VARCHAR(100) NOT NULL,
    `price` DECIMAL(10, 2) NOT NULL,
    `description` TEXT NULL,
    `cover_image` VARCHAR(500) NULL,
    `images` TEXT NULL COMMENT 'JSON数组',
    `wifi_standard` VARCHAR(20) NOT NULL DEFAULT 'wifi6' COMMENT 'wifi4/wifi5/wifi6/wifi6e/wifi7',
    `frequency_band` VARCHAR(20) NOT NULL DEFAULT 'dual' COMMENT '2.4g/5g/dual/tri',
    `max_speed` INT NOT NULL DEFAULT 0 COMMENT '最大速率Mbps',
    `coverage_area` INT NOT NULL DEFAULT 0 COMMENT '覆盖面积㎡',
    `max_devices` INT NOT NULL DEFAULT 0 COMMENT '最大连接设备数',
    `has_mesh` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '支持Mesh组网',
    `has_wifi6` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '支持WiFi6',
    `features` TEXT NULL COMMENT 'JSON数组',
    `rating` DECIMAL(2, 1) NOT NULL DEFAULT 0 COMMENT '评分',
    `review_count` INT NOT NULL DEFAULT 0 COMMENT '评论数',
    `favorite_count` INT NOT NULL DEFAULT 0 COMMENT '收藏数',
    `status` SMALLINT NOT NULL DEFAULT 1 COMMENT '0:下架 1:上架',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序',
    `is_deleted` TINYINT(1) NOT NULL DEFAULT 0,
    `deleted_at` DATETIME(6) NULL,
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    INDEX `idx_product_brand` (`brand`),
    INDEX `idx_product_status` (`status`),
    INDEX `idx_product_wifi_standard` (`wifi_standard`),
    INDEX `idx_product_rating` (`rating`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='WiFi产品表';

-- Favorite table
CREATE TABLE IF NOT EXISTS `favorite` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL,
    `product_id` BIGINT NOT NULL,
    `created_at` DATETIME(6) NOT NULL,
    UNIQUE KEY `uk_user_product` (`user_id`, `product_id`),
    CONSTRAINT `fk_favorite_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_favorite_product` FOREIGN KEY (`product_id`) REFERENCES `wifi_product` (`id`) ON DELETE CASCADE,
    INDEX `idx_favorite_user` (`user_id`),
    INDEX `idx_favorite_product` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏表';

-- Browse history table
CREATE TABLE IF NOT EXISTS `browse_history` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL,
    `product_id` BIGINT NOT NULL,
    `ip_address` VARCHAR(45) NULL COMMENT '浏览时的IP地址',
    `created_at` DATETIME(6) NOT NULL,
    UNIQUE KEY `uk_user_product` (`user_id`, `product_id`),
    CONSTRAINT `fk_browse_history_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_browse_history_product` FOREIGN KEY (`product_id`) REFERENCES `wifi_product` (`id`) ON DELETE CASCADE,
    INDEX `idx_browse_history_user_time` (`user_id`, `created_at`),
    INDEX `idx_browse_history_product` (`product_id`),
    INDEX `idx_browse_history_ip` (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='浏览历史表';

-- Comment table
CREATE TABLE IF NOT EXISTS `comment` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL,
    `product_id` BIGINT NOT NULL,
    `parent_id` BIGINT NULL,
    `content` TEXT NOT NULL,
    `rating` SMALLINT NOT NULL DEFAULT 5 COMMENT '1-5分',
    `images` TEXT NULL COMMENT 'JSON数组',
    `like_count` INT NOT NULL DEFAULT 0,
    `status` SMALLINT NOT NULL DEFAULT 1 COMMENT '0:待审核 1:已通过 2:已拒绝',
    `ip_address` VARCHAR(45) NULL COMMENT '评论时的IP地址',
    `is_deleted` TINYINT(1) NOT NULL DEFAULT 0,
    `deleted_at` DATETIME(6) NULL,
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    CONSTRAINT `fk_comment_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_comment_product` FOREIGN KEY (`product_id`) REFERENCES `wifi_product` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_comment_parent` FOREIGN KEY (`parent_id`) REFERENCES `comment` (`id`) ON DELETE CASCADE,
    INDEX `idx_comment_user` (`user_id`),
    INDEX `idx_comment_product` (`product_id`),
    INDEX `idx_comment_status` (`status`),
    INDEX `idx_comment_rating` (`rating`),
    INDEX `idx_comment_ip` (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评论表';

-- Comment like table
CREATE TABLE IF NOT EXISTS `comment_like` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL,
    `comment_id` BIGINT NOT NULL,
    `created_at` DATETIME(6) NOT NULL,
    UNIQUE KEY `uk_user_comment` (`user_id`, `comment_id`),
    CONSTRAINT `fk_like_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_like_comment` FOREIGN KEY (`comment_id`) REFERENCES `comment` (`id`) ON DELETE CASCADE,
    INDEX `idx_like_user` (`user_id`),
    INDEX `idx_like_comment` (`comment_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评论点赞表';

-- Django required tables (will be created by migrations, but schema provided for reference)
-- auth_group, auth_permission, auth_group_permissions, user_groups, user_user_permissions
-- django_admin_log, django_content_type, django_migrations, django_session
-- token_blacklist_blacklistedtoken, token_blacklist_outstandingtoken
