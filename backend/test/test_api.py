"""
API 接口测试脚本
使用方法: python test_api.py [--base-url http://localhost:8000]
"""
import requests
import json
import sys
import argparse
from datetime import datetime

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

class APITester:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url.rstrip('/')
        self.access_token = None
        self.refresh_token = None
        self.user_id = None
        self.product_id = None
        self.favorite_id = None
        self.comment_id = None
        self.results = {'passed': 0, 'failed': 0, 'tests': []}

    def log(self, message, color=None):
        if color:
            print(f"{color}{message}{Colors.END}")
        else:
            print(message)

    def log_test(self, name, success, response=None, error=None):
        status = "✓ PASS" if success else "✗ FAIL"
        color = Colors.GREEN if success else Colors.RED
        self.log(f"  {status}: {name}", color)
        
        if success:
            self.results['passed'] += 1
        else:
            self.results['failed'] += 1
            if error:
                self.log(f"    Error: {error}", Colors.RED)
            if response:
                self.log(f"    Response: {response.text[:200]}", Colors.YELLOW)
        
        self.results['tests'].append({
            'name': name,
            'success': success,
            'error': error
        })

    def request(self, method, endpoint, data=None, auth=True, files=None):
        url = f"{self.base_url}{endpoint}"
        headers = {'Content-Type': 'application/json'} if not files else {}
        
        if auth and self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=data, timeout=10)
            elif method == 'POST':
                if files:
                    response = requests.post(url, headers=headers, files=files, timeout=10)
                else:
                    response = requests.post(url, headers=headers, json=data, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, headers=headers, json=data, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                return None
            return response
        except Exception as e:
            self.log(f"    Request error: {str(e)}", Colors.RED)
            return None

    # ==================== 认证模块测试 ====================
    def test_auth_module(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试认证模块 (Auth Module)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        # 1. 用户注册
        self.log("\n[1] 用户注册")
        timestamp = datetime.now().strftime('%H%M%S')
        test_user = {
            'username': f'testuser_{timestamp}',
            'password': 'Test123456',
            'password_confirm': 'Test123456',
            'email': f'test_{timestamp}@example.com'
        }
        response = self.request('POST', '/api/auth/register/', test_user, auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("用户注册", data.get('code') == 0, response)
        else:
            self.log_test("用户注册", False, response)

        # 2. 用户登录
        self.log("\n[2] 用户登录")
        login_data = {
            'username': test_user['username'],
            'password': test_user['password']
        }
        response = self.request('POST', '/api/auth/login/', login_data, auth=False)
        if response and response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and data.get('data'):
                self.access_token = data['data'].get('access_token')
                self.refresh_token = data['data'].get('refresh_token')
                self.user_id = data['data'].get('user', {}).get('id')
                self.log_test("用户登录", True)
            else:
                self.log_test("用户登录", False, response)
        else:
            self.log_test("用户登录", False, response)

        # 3. 刷新Token
        self.log("\n[3] 刷新Token")
        if self.refresh_token:
            response = self.request('POST', '/api/auth/refresh/', 
                                   {'refresh_token': self.refresh_token}, auth=False)
            if response and response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    self.access_token = data['data'].get('access_token')
                    self.refresh_token = data['data'].get('refresh_token')
                self.log_test("刷新Token", data.get('code') == 0, response)
            else:
                self.log_test("刷新Token", False, response)
        else:
            self.log_test("刷新Token", False, error="No refresh token")

        # 4. 登录失败测试
        self.log("\n[4] 登录失败测试（错误密码）")
        response = self.request('POST', '/api/auth/login/', 
                               {'username': 'wronguser', 'password': 'wrongpass'}, auth=False)
        self.log_test("登录失败返回错误", response is not None and response.status_code == 400, response)

    # ==================== 用户模块测试 ====================
    def test_user_module(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试用户模块 (User Module)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        # 1. 获取当前用户信息
        self.log("\n[1] 获取当前用户信息")
        response = self.request('GET', '/api/users/me/')
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取当前用户", data.get('code') == 0, response)
        else:
            self.log_test("获取当前用户", False, response)

        # 2. 更新用户信息
        self.log("\n[2] 更新用户信息")
        update_data = {'email': 'updated@example.com', 'phone': '13800138000'}
        response = self.request('PUT', '/api/users/me/', update_data)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("更新用户信息", data.get('code') == 0, response)
        else:
            self.log_test("更新用户信息", False, response)

        # 3. 获取用户资料
        self.log("\n[3] 获取用户资料")
        response = self.request('GET', '/api/users/profile/')
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取用户资料", data.get('code') == 0, response)
        else:
            self.log_test("获取用户资料", False, response)

        # 4. 更新用户资料
        self.log("\n[4] 更新用户资料")
        profile_data = {
            'nickname': '测试昵称',
            'gender': 1,
            'bio': '这是测试简介'
        }
        response = self.request('PUT', '/api/users/profile/', profile_data)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("更新用户资料", data.get('code') == 0, response)
        else:
            self.log_test("更新用户资料", False, response)

        # 5. 修改密码
        self.log("\n[5] 修改密码")
        password_data = {
            'old_password': 'Test123456',
            'new_password': 'NewTest123456',
            'new_password_confirm': 'NewTest123456'
        }
        response = self.request('POST', '/api/users/password/', password_data)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("修改密码", data.get('code') == 0, response)
        else:
            self.log_test("修改密码", False, response)

    # ==================== 产品模块测试 ====================
    def test_product_module(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试产品模块 (Product Module)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        # 1. 获取产品列表
        self.log("\n[1] 获取产品列表")
        response = self.request('GET', '/api/products/', auth=False)
        if response and response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and data.get('data', {}).get('list'):
                self.product_id = data['data']['list'][0].get('id')
            self.log_test("获取产品列表", data.get('code') == 0, response)
        else:
            self.log_test("获取产品列表", False, response)

        # 2. 获取产品列表（带筛选）
        self.log("\n[2] 获取产品列表（带筛选）")
        params = {'wifi_standard': 'wifi6', 'has_mesh': 'true', 'ordering': '-rating'}
        response = self.request('GET', '/api/products/', data=params, auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("产品列表筛选", data.get('code') == 0, response)
        else:
            self.log_test("产品列表筛选", False, response)

        # 3. 获取产品详情
        self.log("\n[3] 获取产品详情")
        if self.product_id:
            response = self.request('GET', f'/api/products/{self.product_id}/', auth=False)
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("获取产品详情", data.get('code') == 0, response)
            else:
                self.log_test("获取产品详情", False, response)
        else:
            self.log_test("获取产品详情", False, error="No product_id")

        # 4. 搜索产品
        self.log("\n[4] 搜索产品")
        response = self.request('GET', '/api/products/search/', data={'keyword': 'WiFi'}, auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("搜索产品", data.get('code') == 0, response)
        else:
            self.log_test("搜索产品", False, response)

        # 5. 获取推荐产品
        self.log("\n[5] 获取推荐产品")
        response = self.request('GET', '/api/products/recommend/', auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取推荐产品", data.get('code') == 0, response)
        else:
            self.log_test("获取推荐产品", False, response)

        # 6. 获取品牌列表
        self.log("\n[6] 获取品牌列表")
        response = self.request('GET', '/api/products/brands/', auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取品牌列表", data.get('code') == 0, response)
        else:
            self.log_test("获取品牌列表", False, response)

    # ==================== 收藏模块测试 ====================
    def test_favorite_module(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试收藏模块 (Favorite Module)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        if not self.product_id:
            self.log("  跳过收藏测试：没有可用的产品ID", Colors.YELLOW)
            return

        # 1. 添加收藏
        self.log("\n[1] 添加收藏")
        response = self.request('POST', '/api/favorites/', {'product_id': self.product_id})
        if response and response.status_code in [200, 201]:
            data = response.json()
            if data.get('code') == 0 and data.get('data'):
                self.favorite_id = data['data'].get('id')
            self.log_test("添加收藏", data.get('code') == 0, response)
        else:
            self.log_test("添加收藏", False, response)

        # 2. 获取收藏列表
        self.log("\n[2] 获取收藏列表")
        response = self.request('GET', '/api/favorites/')
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取收藏列表", data.get('code') == 0, response)
        else:
            self.log_test("获取收藏列表", False, response)

        # 3. 检查收藏状态
        self.log("\n[3] 检查收藏状态")
        response = self.request('GET', f'/api/favorites/check/{self.product_id}/')
        if response and response.status_code == 200:
            data = response.json()
            is_favorited = data.get('data', {}).get('is_favorited', False)
            self.log_test("检查收藏状态", data.get('code') == 0 and is_favorited, response)
        else:
            self.log_test("检查收藏状态", False, response)

        # 4. 切换收藏状态（取消）
        self.log("\n[4] 切换收藏状态（取消收藏）")
        response = self.request('POST', f'/api/favorites/toggle/{self.product_id}/')
        if response and response.status_code == 200:
            data = response.json()
            is_favorited = data.get('data', {}).get('is_favorited', True)
            self.log_test("切换收藏（取消）", data.get('code') == 0 and not is_favorited, response)
        else:
            self.log_test("切换收藏（取消）", False, response)

        # 5. 切换收藏状态（添加）
        self.log("\n[5] 切换收藏状态（添加收藏）")
        response = self.request('POST', f'/api/favorites/toggle/{self.product_id}/')
        if response and response.status_code == 200:
            data = response.json()
            is_favorited = data.get('data', {}).get('is_favorited', False)
            self.favorite_id = data.get('data', {}).get('favorite_id')
            self.log_test("切换收藏（添加）", data.get('code') == 0 and is_favorited, response)
        else:
            self.log_test("切换收藏（添加）", False, response)

        # 6. 取消收藏（通过ID）
        self.log("\n[6] 取消收藏（通过ID）")
        if self.favorite_id:
            response = self.request('DELETE', f'/api/favorites/{self.favorite_id}/')
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("取消收藏", data.get('code') == 0, response)
            else:
                self.log_test("取消收藏", False, response)
        else:
            self.log_test("取消收藏", False, error="No favorite_id")

    # ==================== 评论模块测试 ====================
    def test_comment_module(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试评论模块 (Comment Module)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        if not self.product_id:
            self.log("  跳过评论测试：没有可用的产品ID", Colors.YELLOW)
            return

        # 1. 发表评论
        self.log("\n[1] 发表评论")
        comment_data = {
            'product': self.product_id,
            'content': '这是一条测试评论，产品非常好用！信号强，速度快。',
            'rating': 5
        }
        response = self.request('POST', '/api/comments/', comment_data)
        if response and response.status_code in [200, 201]:
            data = response.json()
            if data.get('code') == 0 and data.get('data'):
                self.comment_id = data['data'].get('id')
            self.log_test("发表评论", data.get('code') == 0, response)
        else:
            self.log_test("发表评论", False, response)

        # 2. 获取评论列表
        self.log("\n[2] 获取评论列表")
        response = self.request('GET', '/api/comments/', auth=False)
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取评论列表", data.get('code') == 0, response)
        else:
            self.log_test("获取评论列表", False, response)

        # 3. 获取产品评论
        self.log("\n[3] 获取产品评论")
        response = self.request('GET', f'/api/comments/product/{self.product_id}/', auth=False)
        if response and response.status_code == 200:
            data = response.json()
            has_stats = 'statistics' in data.get('data', {})
            self.log_test("获取产品评论", data.get('code') == 0 and has_stats, response)
        else:
            self.log_test("获取产品评论", False, response)

        # 4. 获取评论详情
        self.log("\n[4] 获取评论详情")
        if self.comment_id:
            response = self.request('GET', f'/api/comments/{self.comment_id}/', auth=False)
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("获取评论详情", data.get('code') == 0, response)
            else:
                self.log_test("获取评论详情", False, response)
        else:
            self.log_test("获取评论详情", False, error="No comment_id")

        # 5. 更新评论
        self.log("\n[5] 更新评论")
        if self.comment_id:
            update_data = {'content': '更新后的评论内容，依然觉得很好用！', 'rating': 4}
            response = self.request('PUT', f'/api/comments/{self.comment_id}/', update_data)
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("更新评论", data.get('code') == 0, response)
            else:
                self.log_test("更新评论", False, response)
        else:
            self.log_test("更新评论", False, error="No comment_id")

        # 6. 点赞评论
        self.log("\n[6] 点赞评论")
        if self.comment_id:
            response = self.request('POST', f'/api/comments/{self.comment_id}/like/')
            if response and response.status_code == 200:
                data = response.json()
                is_liked = data.get('data', {}).get('is_liked', False)
                self.log_test("点赞评论", data.get('code') == 0 and is_liked, response)
            else:
                self.log_test("点赞评论", False, response)
        else:
            self.log_test("点赞评论", False, error="No comment_id")

        # 7. 取消点赞
        self.log("\n[7] 取消点赞")
        if self.comment_id:
            response = self.request('POST', f'/api/comments/{self.comment_id}/like/')
            if response and response.status_code == 200:
                data = response.json()
                is_liked = data.get('data', {}).get('is_liked', True)
                self.log_test("取消点赞", data.get('code') == 0 and not is_liked, response)
            else:
                self.log_test("取消点赞", False, response)
        else:
            self.log_test("取消点赞", False, error="No comment_id")

        # 8. 获取我的评论
        self.log("\n[8] 获取我的评论")
        response = self.request('GET', '/api/comments/my/')
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("获取我的评论", data.get('code') == 0, response)
        else:
            self.log_test("获取我的评论", False, response)

        # 9. 删除评论
        self.log("\n[9] 删除评论")
        if self.comment_id:
            response = self.request('DELETE', f'/api/comments/{self.comment_id}/')
            if response and response.status_code == 200:
                data = response.json()
                self.log_test("删除评论", data.get('code') == 0, response)
            else:
                self.log_test("删除评论", False, response)
        else:
            self.log_test("删除评论", False, error="No comment_id")

    # ==================== 认证保护测试 ====================
    def test_auth_protection(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试认证保护 (Auth Protection)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        # 保存当前token
        saved_token = self.access_token
        self.access_token = None

        # 1. 未认证访问受保护接口
        self.log("\n[1] 未认证访问用户信息")
        response = self.request('GET', '/api/users/me/', auth=False)
        self.log_test("未认证返回401", response is not None and response.status_code == 401, response)

        # 2. 未认证访问收藏列表
        self.log("\n[2] 未认证访问收藏列表")
        response = self.request('GET', '/api/favorites/', auth=False)
        self.log_test("未认证返回401", response is not None and response.status_code == 401, response)

        # 3. 公开接口无需认证
        self.log("\n[3] 公开接口无需认证（产品列表）")
        response = self.request('GET', '/api/products/', auth=False)
        self.log_test("公开接口正常访问", response is not None and response.status_code == 200, response)

        # 恢复token
        self.access_token = saved_token

    # ==================== 登出测试 ====================
    def test_logout(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("测试登出 (Logout)", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        self.log("\n[1] 用户登出")
        response = self.request('POST', '/api/auth/logout/', {'refresh_token': self.refresh_token})
        if response and response.status_code == 200:
            data = response.json()
            self.log_test("用户登出", data.get('code') == 0, response)
        else:
            self.log_test("用户登出", False, response)

    def run_all_tests(self):
        self.log("\n" + "="*60, Colors.BLUE)
        self.log(f"  WiFi 产品后端 API 测试", Colors.BLUE)
        self.log(f"  Base URL: {self.base_url}", Colors.BLUE)
        self.log(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", Colors.BLUE)
        self.log("="*60, Colors.BLUE)

        # 运行所有测试
        self.test_auth_module()
        self.test_user_module()
        self.test_product_module()
        self.test_favorite_module()
        self.test_comment_module()
        self.test_auth_protection()
        self.test_logout()

        # 输出测试结果
        self.log("\n" + "="*60, Colors.BLUE)
        self.log("  测试结果汇总", Colors.BLUE)
        self.log("="*60, Colors.BLUE)
        
        total = self.results['passed'] + self.results['failed']
        pass_rate = (self.results['passed'] / total * 100) if total > 0 else 0
        
        self.log(f"\n  总计: {total} 个测试")
        self.log(f"  通过: {self.results['passed']} 个", Colors.GREEN)
        self.log(f"  失败: {self.results['failed']} 个", Colors.RED if self.results['failed'] > 0 else None)
        self.log(f"  通过率: {pass_rate:.1f}%\n")

        if self.results['failed'] > 0:
            self.log("  失败的测试:", Colors.RED)
            for test in self.results['tests']:
                if not test['success']:
                    self.log(f"    - {test['name']}: {test.get('error', 'Unknown error')}", Colors.RED)

        return self.results['failed'] == 0


def main():
    parser = argparse.ArgumentParser(description='WiFi Product API Tester')
    parser.add_argument('--base-url', default='http://localhost:8000', help='API base URL')
    args = parser.parse_args()

    tester = APITester(args.base_url)
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
