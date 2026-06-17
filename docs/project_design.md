# WiFi 产品后端系统设计文档

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Client["客户端"]
        MP[微信小程序]
        WEB[Web管理端]
    end

    subgraph Backend["Django后端"]
        API[Django REST Framework API]
        AUTH[JWT认证模块]
        CACHE[Redis缓存]
    end

    subgraph Database["数据层"]
        MYSQL[(MySQL 8.0)]
    end

    MP --> API
    WEB --> API
    API --> AUTH
    API --> CACHE
    AUTH --> MYSQL
    API --> MYSQL
    CACHE --> MYSQL
```

## 2. ER 图

```mermaid
erDiagram
    User ||--o{ Favorite : has
    User ||--o{ Comment : writes
    User ||--o{ UserLoginLog : logs
    WiFiProduct ||--o{ Favorite : collected_by
    WiFiProduct ||--o{ Comment : has
    User ||--o{ UserProfile : has

    User {
        bigint id PK
        varchar username UK
        varchar password
        varchar email
        varchar phone
        varchar avatar
        varchar last_login_ip
        tinyint status
        datetime created_at
        datetime updated_at
    }

    UserProfile {
        bigint id PK
        bigint user_id FK
        varchar nickname
        tinyint gender
        date birthday
        varchar address
        text bio
        datetime created_at
        datetime updated_at
    }

    UserLoginLog {
        bigint id PK
        bigint user_id FK
        varchar ip_address
        varchar user_agent
        datetime login_time
    }

    WiFiProduct {
        bigint id PK
        varchar name
        varchar brand
        varchar model
        decimal price
        text description
        varchar cover_image
        text images
        varchar wifi_standard
        varchar frequency_band
        int max_speed
        int coverage_area
        int max_devices
        tinyint has_mesh
        tinyint has_wifi6
        text features
        decimal rating
        int review_count
        int favorite_count
        tinyint status
        datetime created_at
        datetime updated_at
    }

    Favorite {
        bigint id PK
        bigint user_id FK
        bigint product_id FK
        datetime created_at
    }

    Comment {
        bigint id PK
        bigint user_id FK
        bigint product_id FK
        bigint parent_id FK
        text content
        tinyint rating
        text images
        int like_count
        varchar ip_address
        tinyint status
        datetime created_at
        datetime updated_at
    }
```

## 3. 接口清单

### 3.1 认证模块 (AuthController)

| 方法 | 路径                | 描述           |
| ---- | ------------------- | -------------- |
| POST | /api/auth/register/ | 用户注册       |
| POST | /api/auth/login/    | 用户登录       |
| POST | /api/auth/logout/   | 用户登出       |
| POST | /api/auth/refresh/  | 刷新Token      |
| POST | /api/auth/wx-login/ | 微信小程序登录 |

### 3.2 用户模块 (UserController)

| 方法 | 路径                | 描述             |
| ---- | ------------------- | ---------------- |
| GET  | /api/users/me/      | 获取当前用户信息 |
| PUT  | /api/users/me/      | 更新当前用户信息 |
| GET  | /api/users/profile/ | 获取用户详细资料 |
| PUT  | /api/users/profile/ | 更新用户详细资料 |
| POST | /api/users/avatar/  | 上传用户头像     |

### 3.3 WiFi产品模块 (ProductController)

| 方法 | 路径                         | 描述         |
| ---- | ---------------------------- | ------------ |
| GET  | /api/products/               | 获取产品列表 |
| GET  | /api/products/{id}/          | 获取产品详情 |
| GET  | /api/products/search/        | 搜索产品     |
| GET  | /api/products/recommend/     | 获取推荐产品 |
| GET  | /api/products/{id}/comments/ | 获取产品评论 |

### 3.4 收藏模块 (FavoriteController)

| 方法   | 路径                               | 描述           |
| ------ | ---------------------------------- | -------------- |
| GET    | /api/favorites/                    | 获取收藏列表   |
| POST   | /api/favorites/                    | 添加收藏       |
| DELETE | /api/favorites/{id}/               | 取消收藏       |
| GET    | /api/favorites/check/{product_id}/ | 检查是否已收藏 |

### 3.5 评论模块 (CommentController)

| 方法   | 路径                     | 描述         |
| ------ | ------------------------ | ------------ |
| GET    | /api/comments/           | 获取评论列表 |
| POST   | /api/comments/           | 发表评论     |
| PUT    | /api/comments/{id}/      | 更新评论     |
| DELETE | /api/comments/{id}/      | 删除评论     |
| POST   | /api/comments/{id}/like/ | 点赞评论     |
| GET    | /api/comments/my/        | 获取我的评论 |

### 3.6 管理后台模块 (AdminController)

| 方法   | 路径                             | 描述         |
| ------ | -------------------------------- | ------------ |
| GET    | /api/admin/users/                | 用户管理列表 |
| PUT    | /api/admin/users/{id}/status/    | 更新用户状态 |
| GET    | /api/admin/products/             | 产品管理列表 |
| POST   | /api/admin/products/             | 创建产品     |
| PUT    | /api/admin/products/{id}/        | 更新产品     |
| DELETE | /api/admin/products/{id}/        | 删除产品     |
| GET    | /api/admin/comments/             | 评论管理列表 |
| PUT    | /api/admin/comments/{id}/status/ | 审核评论     |

## 4. 技术栈

- **框架**: Django 4.2 + Django REST Framework 3.14
- **数据库**: MySQL 8.0
- **缓存**: Redis 7.0
- **认证**: JWT (djangorestframework-simplejwt)
- **文档**: drf-spectacular (OpenAPI 3.0)
- **日志**: Python logging + 自定义中间件
- **部署**: Docker + Gunicorn + Nginx

## 5. 目录结构

```
backend/
├── config/                 # 项目配置
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py        # 基础配置
│   │   ├── development.py # 开发环境
│   │   └── production.py  # 生产环境
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/                   # 应用模块
│   ├── __init__.py
│   ├── users/             # 用户模块
│   ├── products/          # 产品模块
│   ├── favorites/         # 收藏模块
│   ├── comments/          # 评论模块
│   └── common/            # 公共模块
├── utils/                  # 工具类
│   ├── __init__.py
│   ├── exceptions.py      # 异常处理
│   ├── pagination.py      # 分页
│   ├── permissions.py     # 权限
│   ├── response.py        # 统一响应
│   └── ip.py              # IP地址获取工具
├── middleware/             # 中间件
│   ├── __init__.py
│   └── logging.py         # 日志中间件
├── scripts/               # 脚本
│   └── init_data.py       # 初始化数据
├── manage.py
├── requirements.txt
├── Dockerfile
└── .env.example
```
