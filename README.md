# WiFi 产品后端系统

基于 Django + Django REST Framework 构建的 WiFi 产品管理后端 API 服务。

## How to Run

### Docker Compose 一键启动（推荐）

```bash
# 1. 启动所有服务
docker-compose up --build -d

# 2. 创建管理员账号
docker exec wifi_product_backend python manage.py shell -c "
from apps.users.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin123456')
    print('Admin user created')
"

# 3. 查看日志
docker-compose logs -f backend
```

### 本地开发

```bash
# 1. 创建虚拟环境
cd label-00312/backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库连接

# 4. 创建数据库
mysql -u root -p -e "CREATE DATABASE wifi_product CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 5. 执行迁移
python manage.py migrate

# 6. 创建超级用户
python manage.py createsuperuser

# 7. 启动开发服务器
python manage.py runserver 0.0.0.0:8000
```

## 服务端口

| 服务        | 端口 | 说明                    |
| ----------- | ---- | ----------------------- |
| Nginx       | 8082 | 反向代理（推荐访问入口）|
| Backend API | 8000 | Django REST API         |
| MySQL       | 3306 | 数据库                  |
| Redis       | 6379 | 缓存                    |

## 访问地址

| 功能           | 地址                                |
| -------------- | ----------------------------------- |
| API 文档       | http://localhost:8082/api/docs/     |
| Django Admin   | http://localhost:8082/admin/        |
| API 根路径     | http://localhost:8082/api/          |
| 健康检查       | http://localhost:8082/health        |

> 也可以直接访问后端 8000 端口：http://localhost:8000/api/docs/

## 测试账号

| 角色   | 用户名 | 密码        |
| ------ | ------ | ----------- |
| 管理员 | admin  | admin123456 |

## API 测试

### 方式一：Swagger UI（推荐）

访问 http://localhost:8082/api/docs/ 使用交互式 API 文档测试

### 方式二：cURL 手动测试

```bash
# 1. 用户注册
curl -X POST http://localhost:8082/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Test123456","password_confirm":"Test123456"}'

# 2. 用户登录
curl -X POST http://localhost:8082/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"Test123456"}'

# 3. 获取产品列表（无需认证）
curl http://localhost:8082/api/products/

# 4. 获取用户信息（需要认证）
curl http://localhost:8082/api/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# 5. 添加收藏
curl -X POST http://localhost:8082/api/favorites/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"product_id":1}'

# 6. 发表评论
curl -X POST http://localhost:8082/api/comments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"product":1,"content":"很好用的路由器！","rating":5}'
```

### 方式三：Python 测试脚本

```bash
pip install requests
cd label-00312/backend/test
python test_api.py --base-url http://localhost:8082
```

## 题目内容

为这个程序写一个后端，用户的个人信息，用户的收藏与评论，显示在产品详情的评论数据，Wi-Fi的详情信息都使用SQL保存在后端，请使用Django框架搭建。

### 功能模块

1. **用户模块**
   - 用户注册/登录（JWT认证）
   - 微信小程序登录
   - 用户信息管理
   - 用户资料管理
   - 头像上传
   - **登录IP记录**（记录用户登录时的网络信息）

2. **WiFi产品模块**
   - 产品列表（支持筛选、排序、分页）
   - 产品详情
   - 产品搜索
   - 推荐产品
   - 品牌列表

3. **收藏模块**
   - 收藏列表
   - 添加/取消收藏
   - 收藏状态检查

4. **评论模块**
   - 评论列表
   - 发表评论（**记录评论IP**）
   - 评论点赞
   - 我的评论
   - 产品评论统计

5. **管理后台**
   - 产品管理（CRUD）
   - 评论审核
   - 用户管理
   - **登录日志查看**

### API 接口

#### 认证接口

- `POST /api/auth/register/` - 用户注册
- `POST /api/auth/login/` - 用户登录
- `POST /api/auth/logout/` - 用户登出
- `POST /api/auth/refresh/` - 刷新Token
- `POST /api/auth/wx-login/` - 微信登录

#### 用户接口

- `GET /api/users/me/` - 获取当前用户
- `PUT /api/users/me/` - 更新用户信息
- `GET /api/users/profile/` - 获取用户资料
- `PUT /api/users/profile/` - 更新用户资料
- `POST /api/users/avatar/` - 上传头像

#### 产品接口

- `GET /api/products/` - 产品列表
- `GET /api/products/{id}/` - 产品详情
- `GET /api/products/search/` - 搜索产品
- `GET /api/products/recommend/` - 推荐产品
- `GET /api/products/brands/` - 品牌列表

#### 收藏接口

- `GET /api/favorites/` - 收藏列表
- `POST /api/favorites/` - 添加收藏
- `DELETE /api/favorites/{id}/` - 取消收藏
- `GET /api/favorites/check/{product_id}/` - 检查收藏状态
- `POST /api/favorites/toggle/{product_id}/` - 切换收藏

#### 评论接口

- `GET /api/comments/` - 评论列表
- `POST /api/comments/` - 发表评论
- `GET /api/comments/{id}/` - 评论详情
- `PUT /api/comments/{id}/` - 更新评论
- `DELETE /api/comments/{id}/` - 删除评论
- `POST /api/comments/{id}/like/` - 点赞评论
- `GET /api/comments/my/` - 我的评论
- `GET /api/comments/product/{product_id}/` - 产品评论

## 技术栈

- **框架**: Django 4.2 + Django REST Framework 3.14
- **数据库**: MySQL 8.0
- **缓存**: Redis 7.0
- **认证**: JWT (djangorestframework-simplejwt)
- **文档**: drf-spectacular (OpenAPI 3.0)
- **部署**: Docker + Gunicorn + Nginx

## 项目结构

```
backend/
├── config/                 # 项目配置
│   ├── settings/
│   │   ├── base.py        # 基础配置
│   │   ├── development.py # 开发环境
│   │   └── production.py  # 生产环境
│   ├── urls.py
│   └── wsgi.py
├── apps/                   # 应用模块
│   ├── common/            # 公共模块
│   ├── users/             # 用户模块
│   ├── products/          # 产品模块
│   ├── favorites/         # 收藏模块
│   └── comments/          # 评论模块
├── utils/                  # 工具类
│   ├── exceptions.py      # 异常处理
│   ├── pagination.py      # 分页
│   ├── permissions.py     # 权限
│   ├── response.py        # 统一响应
│   └── ip.py              # IP地址获取工具
├── middleware/             # 中间件
│   └── logging.py         # 日志中间件
├── scripts/               # 脚本
│   ├── init_data.py       # 初始化数据
│   └── schema.sql         # 数据库Schema
├── manage.py
├── requirements.txt
└── Dockerfile
```
