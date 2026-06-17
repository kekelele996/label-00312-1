# WiFi Product API Test Script (PowerShell)
# Usage: .\test_api.ps1 [-BaseUrl "http://localhost:8000"]

param(
    [string]$BaseUrl = "http://localhost:8000"
)

$ErrorActionPreference = "Continue"

# Colors
function Write-Success { param($msg) Write-Host "  ✓ PASS: $msg" -ForegroundColor Green }
function Write-Fail { param($msg) Write-Host "  ✗ FAIL: $msg" -ForegroundColor Red }
function Write-Info { param($msg) Write-Host $msg -ForegroundColor Cyan }
function Write-Section { param($msg) Write-Host "`n$("="*60)`n  $msg`n$("="*60)" -ForegroundColor Blue }

# Global variables
$script:AccessToken = ""
$script:RefreshToken = ""
$script:ProductId = $null
$script:FavoriteId = $null
$script:CommentId = $null
$script:TestUser = @{
    username = "testuser_$(Get-Date -Format 'HHmmss')"
    password = "Test123456"
}

function Invoke-Api {
    param(
        [string]$Method,
        [string]$Endpoint,
        [hashtable]$Body = @{},
        [bool]$Auth = $true
    )
    
    $headers = @{ "Content-Type" = "application/json" }
    if ($Auth -and $script:AccessToken) {
        $headers["Authorization"] = "Bearer $($script:AccessToken)"
    }
    
    $uri = "$BaseUrl$Endpoint"
    
    try {
        if ($Method -eq "GET") {
            $response = Invoke-RestMethod -Uri $uri -Method $Method -Headers $headers -ErrorAction Stop
        } else {
            $jsonBody = $Body | ConvertTo-Json -Depth 10
            $response = Invoke-RestMethod -Uri $uri -Method $Method -Headers $headers -Body $jsonBody -ErrorAction Stop
        }
        return @{ Success = $true; Data = $response }
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__
        return @{ Success = $false; StatusCode = $statusCode; Error = $_.Exception.Message }
    }
}

# ==================== Auth Tests ====================
Write-Section "测试认证模块 (Auth Module)"

Write-Host "`n[1] 用户注册"
$result = Invoke-Api -Method "POST" -Endpoint "/api/auth/register/" -Body @{
    username = $script:TestUser.username
    password = $script:TestUser.password
    password_confirm = $script:TestUser.password
    email = "$($script:TestUser.username)@example.com"
} -Auth $false

if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "用户注册"
} else {
    Write-Fail "用户注册"
}

Write-Host "`n[2] 用户登录"
$result = Invoke-Api -Method "POST" -Endpoint "/api/auth/login/" -Body @{
    username = $script:TestUser.username
    password = $script:TestUser.password
} -Auth $false

if ($result.Success -and $result.Data.code -eq 0) {
    $script:AccessToken = $result.Data.data.access_token
    $script:RefreshToken = $result.Data.data.refresh_token
    Write-Success "用户登录"
} else {
    Write-Fail "用户登录"
}

Write-Host "`n[3] 刷新Token"
$result = Invoke-Api -Method "POST" -Endpoint "/api/auth/refresh/" -Body @{
    refresh_token = $script:RefreshToken
} -Auth $false

if ($result.Success -and $result.Data.code -eq 0) {
    $script:AccessToken = $result.Data.data.access_token
    $script:RefreshToken = $result.Data.data.refresh_token
    Write-Success "刷新Token"
} else {
    Write-Fail "刷新Token"
}

# ==================== User Tests ====================
Write-Section "测试用户模块 (User Module)"

Write-Host "`n[1] 获取当前用户"
$result = Invoke-Api -Method "GET" -Endpoint "/api/users/me/"
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "获取当前用户"
} else {
    Write-Fail "获取当前用户"
}

Write-Host "`n[2] 更新用户信息"
$result = Invoke-Api -Method "PUT" -Endpoint "/api/users/me/" -Body @{
    email = "updated@example.com"
    phone = "13800138000"
}
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "更新用户信息"
} else {
    Write-Fail "更新用户信息"
}

Write-Host "`n[3] 获取用户资料"
$result = Invoke-Api -Method "GET" -Endpoint "/api/users/profile/"
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "获取用户资料"
} else {
    Write-Fail "获取用户资料"
}

Write-Host "`n[4] 更新用户资料"
$result = Invoke-Api -Method "PUT" -Endpoint "/api/users/profile/" -Body @{
    nickname = "测试昵称"
    gender = 1
    bio = "测试简介"
}
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "更新用户资料"
} else {
    Write-Fail "更新用户资料"
}

# ==================== Product Tests ====================
Write-Section "测试产品模块 (Product Module)"

Write-Host "`n[1] 获取产品列表"
$result = Invoke-Api -Method "GET" -Endpoint "/api/products/" -Auth $false
if ($result.Success -and $result.Data.code -eq 0) {
    if ($result.Data.data.list.Count -gt 0) {
        $script:ProductId = $result.Data.data.list[0].id
    }
    Write-Success "获取产品列表"
} else {
    Write-Fail "获取产品列表"
}

Write-Host "`n[2] 获取产品详情"
if ($script:ProductId) {
    $result = Invoke-Api -Method "GET" -Endpoint "/api/products/$($script:ProductId)/" -Auth $false
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "获取产品详情"
    } else {
        Write-Fail "获取产品详情"
    }
} else {
    Write-Fail "获取产品详情 (无产品ID)"
}

Write-Host "`n[3] 搜索产品"
$result = Invoke-Api -Method "GET" -Endpoint "/api/products/search/?keyword=WiFi" -Auth $false
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "搜索产品"
} else {
    Write-Fail "搜索产品"
}

Write-Host "`n[4] 获取推荐产品"
$result = Invoke-Api -Method "GET" -Endpoint "/api/products/recommend/" -Auth $false
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "获取推荐产品"
} else {
    Write-Fail "获取推荐产品"
}

# ==================== Favorite Tests ====================
Write-Section "测试收藏模块 (Favorite Module)"

if ($script:ProductId) {
    Write-Host "`n[1] 添加收藏"
    $result = Invoke-Api -Method "POST" -Endpoint "/api/favorites/" -Body @{
        product_id = $script:ProductId
    }
    if ($result.Success -and $result.Data.code -eq 0) {
        $script:FavoriteId = $result.Data.data.id
        Write-Success "添加收藏"
    } else {
        Write-Fail "添加收藏"
    }

    Write-Host "`n[2] 获取收藏列表"
    $result = Invoke-Api -Method "GET" -Endpoint "/api/favorites/"
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "获取收藏列表"
    } else {
        Write-Fail "获取收藏列表"
    }

    Write-Host "`n[3] 检查收藏状态"
    $result = Invoke-Api -Method "GET" -Endpoint "/api/favorites/check/$($script:ProductId)/"
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "检查收藏状态"
    } else {
        Write-Fail "检查收藏状态"
    }

    Write-Host "`n[4] 切换收藏状态"
    $result = Invoke-Api -Method "POST" -Endpoint "/api/favorites/toggle/$($script:ProductId)/"
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "切换收藏状态"
    } else {
        Write-Fail "切换收藏状态"
    }
}

# ==================== Comment Tests ====================
Write-Section "测试评论模块 (Comment Module)"

if ($script:ProductId) {
    Write-Host "`n[1] 发表评论"
    $result = Invoke-Api -Method "POST" -Endpoint "/api/comments/" -Body @{
        product = $script:ProductId
        content = "这是一条测试评论，产品非常好用！"
        rating = 5
    }
    if ($result.Success -and $result.Data.code -eq 0) {
        $script:CommentId = $result.Data.data.id
        Write-Success "发表评论"
    } else {
        Write-Fail "发表评论"
    }

    Write-Host "`n[2] 获取评论列表"
    $result = Invoke-Api -Method "GET" -Endpoint "/api/comments/" -Auth $false
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "获取评论列表"
    } else {
        Write-Fail "获取评论列表"
    }

    Write-Host "`n[3] 获取产品评论"
    $result = Invoke-Api -Method "GET" -Endpoint "/api/comments/product/$($script:ProductId)/" -Auth $false
    if ($result.Success -and $result.Data.code -eq 0) {
        Write-Success "获取产品评论"
    } else {
        Write-Fail "获取产品评论"
    }

    if ($script:CommentId) {
        Write-Host "`n[4] 点赞评论"
        $result = Invoke-Api -Method "POST" -Endpoint "/api/comments/$($script:CommentId)/like/"
        if ($result.Success -and $result.Data.code -eq 0) {
            Write-Success "点赞评论"
        } else {
            Write-Fail "点赞评论"
        }

        Write-Host "`n[5] 删除评论"
        $result = Invoke-Api -Method "DELETE" -Endpoint "/api/comments/$($script:CommentId)/"
        if ($result.Success -and $result.Data.code -eq 0) {
            Write-Success "删除评论"
        } else {
            Write-Fail "删除评论"
        }
    }
}

# ==================== Logout ====================
Write-Section "测试登出 (Logout)"

Write-Host "`n[1] 用户登出"
$result = Invoke-Api -Method "POST" -Endpoint "/api/auth/logout/" -Body @{
    refresh_token = $script:RefreshToken
}
if ($result.Success -and $result.Data.code -eq 0) {
    Write-Success "用户登出"
} else {
    Write-Fail "用户登出"
}

Write-Host "`n$("="*60)" -ForegroundColor Blue
Write-Host "  测试完成!" -ForegroundColor Green
Write-Host "$("="*60)`n" -ForegroundColor Blue
