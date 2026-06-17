#!/bin/bash
# WiFi Product API Test Script (Bash/cURL)
# Usage: ./test_api.sh [BASE_URL]

BASE_URL="${1:-http://localhost:8000}"
ACCESS_TOKEN=""
REFRESH_TOKEN=""
PRODUCT_ID=""
FAVORITE_ID=""
COMMENT_ID=""
TEST_USER="testuser_$(date +%H%M%S)"
TEST_PASS="Test123456"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

pass() { echo -e "  ${GREEN}✓ PASS:${NC} $1"; }
fail() { echo -e "  ${RED}✗ FAIL:${NC} $1"; }
section() { echo -e "\n${BLUE}============================================================${NC}"; echo -e "${BLUE}  $1${NC}"; echo -e "${BLUE}============================================================${NC}"; }

# API request helper
api() {
    local method=$1
    local endpoint=$2
    local data=$3
    local auth=${4:-true}
    
    local headers="-H 'Content-Type: application/json'"
    if [ "$auth" = "true" ] && [ -n "$ACCESS_TOKEN" ]; then
        headers="$headers -H 'Authorization: Bearer $ACCESS_TOKEN'"
    fi
    
    if [ "$method" = "GET" ]; then
        eval "curl -s -X GET '$BASE_URL$endpoint' $headers"
    else
        eval "curl -s -X $method '$BASE_URL$endpoint' $headers -d '$data'"
    fi
}

# ==================== Auth Tests ====================
section "测试认证模块 (Auth Module)"

echo -e "\n[1] 用户注册"
result=$(api POST "/api/auth/register/" "{\"username\":\"$TEST_USER\",\"password\":\"$TEST_PASS\",\"password_confirm\":\"$TEST_PASS\",\"email\":\"$TEST_USER@example.com\"}" false)
if echo "$result" | grep -q '"code":0'; then
    pass "用户注册"
else
    fail "用户注册"
fi

echo -e "\n[2] 用户登录"
result=$(api POST "/api/auth/login/" "{\"username\":\"$TEST_USER\",\"password\":\"$TEST_PASS\"}" false)
if echo "$result" | grep -q '"code":0'; then
    ACCESS_TOKEN=$(echo "$result" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    REFRESH_TOKEN=$(echo "$result" | grep -o '"refresh_token":"[^"]*"' | cut -d'"' -f4)
    pass "用户登录"
else
    fail "用户登录"
fi

echo -e "\n[3] 刷新Token"
result=$(api POST "/api/auth/refresh/" "{\"refresh_token\":\"$REFRESH_TOKEN\"}" false)
if echo "$result" | grep -q '"code":0'; then
    ACCESS_TOKEN=$(echo "$result" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    REFRESH_TOKEN=$(echo "$result" | grep -o '"refresh_token":"[^"]*"' | cut -d'"' -f4)
    pass "刷新Token"
else
    fail "刷新Token"
fi

# ==================== User Tests ====================
section "测试用户模块 (User Module)"

echo -e "\n[1] 获取当前用户"
result=$(api GET "/api/users/me/")
if echo "$result" | grep -q '"code":0'; then
    pass "获取当前用户"
else
    fail "获取当前用户"
fi

echo -e "\n[2] 更新用户信息"
result=$(api PUT "/api/users/me/" '{"email":"updated@example.com","phone":"13800138000"}')
if echo "$result" | grep -q '"code":0'; then
    pass "更新用户信息"
else
    fail "更新用户信息"
fi

echo -e "\n[3] 获取用户资料"
result=$(api GET "/api/users/profile/")
if echo "$result" | grep -q '"code":0'; then
    pass "获取用户资料"
else
    fail "获取用户资料"
fi

echo -e "\n[4] 更新用户资料"
result=$(api PUT "/api/users/profile/" '{"nickname":"测试昵称","gender":1,"bio":"测试简介"}')
if echo "$result" | grep -q '"code":0'; then
    pass "更新用户资料"
else
    fail "更新用户资料"
fi

# ==================== Product Tests ====================
section "测试产品模块 (Product Module)"

echo -e "\n[1] 获取产品列表"
result=$(api GET "/api/products/" "" false)
if echo "$result" | grep -q '"code":0'; then
    PRODUCT_ID=$(echo "$result" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
    pass "获取产品列表"
else
    fail "获取产品列表"
fi

echo -e "\n[2] 获取产品详情"
if [ -n "$PRODUCT_ID" ]; then
    result=$(api GET "/api/products/$PRODUCT_ID/" "" false)
    if echo "$result" | grep -q '"code":0'; then
        pass "获取产品详情"
    else
        fail "获取产品详情"
    fi
else
    fail "获取产品详情 (无产品ID)"
fi

echo -e "\n[3] 搜索产品"
result=$(api GET "/api/products/search/?keyword=WiFi" "" false)
if echo "$result" | grep -q '"code":0'; then
    pass "搜索产品"
else
    fail "搜索产品"
fi

echo -e "\n[4] 获取推荐产品"
result=$(api GET "/api/products/recommend/" "" false)
if echo "$result" | grep -q '"code":0'; then
    pass "获取推荐产品"
else
    fail "获取推荐产品"
fi

echo -e "\n[5] 获取品牌列表"
result=$(api GET "/api/products/brands/" "" false)
if echo "$result" | grep -q '"code":0'; then
    pass "获取品牌列表"
else
    fail "获取品牌列表"
fi

# ==================== Favorite Tests ====================
section "测试收藏模块 (Favorite Module)"

if [ -n "$PRODUCT_ID" ]; then
    echo -e "\n[1] 添加收藏"
    result=$(api POST "/api/favorites/" "{\"product_id\":$PRODUCT_ID}")
    if echo "$result" | grep -q '"code":0'; then
        FAVORITE_ID=$(echo "$result" | grep -o '"id":[0-9]*' | cut -d':' -f2)
        pass "添加收藏"
    else
        fail "添加收藏"
    fi

    echo -e "\n[2] 获取收藏列表"
    result=$(api GET "/api/favorites/")
    if echo "$result" | grep -q '"code":0'; then
        pass "获取收藏列表"
    else
        fail "获取收藏列表"
    fi

    echo -e "\n[3] 检查收藏状态"
    result=$(api GET "/api/favorites/check/$PRODUCT_ID/")
    if echo "$result" | grep -q '"code":0'; then
        pass "检查收藏状态"
    else
        fail "检查收藏状态"
    fi

    echo -e "\n[4] 切换收藏状态"
    result=$(api POST "/api/favorites/toggle/$PRODUCT_ID/" "{}")
    if echo "$result" | grep -q '"code":0'; then
        pass "切换收藏状态"
    else
        fail "切换收藏状态"
    fi
fi

# ==================== Comment Tests ====================
section "测试评论模块 (Comment Module)"

if [ -n "$PRODUCT_ID" ]; then
    echo -e "\n[1] 发表评论"
    result=$(api POST "/api/comments/" "{\"product\":$PRODUCT_ID,\"content\":\"这是一条测试评论，产品非常好用！\",\"rating\":5}")
    if echo "$result" | grep -q '"code":0'; then
        COMMENT_ID=$(echo "$result" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
        pass "发表评论"
    else
        fail "发表评论"
    fi

    echo -e "\n[2] 获取评论列表"
    result=$(api GET "/api/comments/" "" false)
    if echo "$result" | grep -q '"code":0'; then
        pass "获取评论列表"
    else
        fail "获取评论列表"
    fi

    echo -e "\n[3] 获取产品评论"
    result=$(api GET "/api/comments/product/$PRODUCT_ID/" "" false)
    if echo "$result" | grep -q '"code":0'; then
        pass "获取产品评论"
    else
        fail "获取产品评论"
    fi

    if [ -n "$COMMENT_ID" ]; then
        echo -e "\n[4] 点赞评论"
        result=$(api POST "/api/comments/$COMMENT_ID/like/" "{}")
        if echo "$result" | grep -q '"code":0'; then
            pass "点赞评论"
        else
            fail "点赞评论"
        fi

        echo -e "\n[5] 获取我的评论"
        result=$(api GET "/api/comments/my/")
        if echo "$result" | grep -q '"code":0'; then
            pass "获取我的评论"
        else
            fail "获取我的评论"
        fi

        echo -e "\n[6] 删除评论"
        result=$(api DELETE "/api/comments/$COMMENT_ID/" "{}")
        if echo "$result" | grep -q '"code":0'; then
            pass "删除评论"
        else
            fail "删除评论"
        fi
    fi
fi

# ==================== Logout ====================
section "测试登出 (Logout)"

echo -e "\n[1] 用户登出"
result=$(api POST "/api/auth/logout/" "{\"refresh_token\":\"$REFRESH_TOKEN\"}")
if echo "$result" | grep -q '"code":0'; then
    pass "用户登出"
else
    fail "用户登出"
fi

echo -e "\n${BLUE}============================================================${NC}"
echo -e "${GREEN}  测试完成!${NC}"
echo -e "${BLUE}============================================================${NC}\n"
