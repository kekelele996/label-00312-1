"""
Initialize database with sample data
Run: python manage.py shell < scripts/init_data.py
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User, UserProfile
from apps.products.models import WiFiProduct
from apps.comments.models import Comment
from apps.favorites.models import Favorite
import json


def create_admin_user():
    """Create admin user"""
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            password='admin123456',
            email='admin@example.com'
        )
        admin.profile.nickname = '管理员'
        admin.profile.save()
        print('Admin user created: admin / admin123456')
    else:
        print('Admin user already exists')


def create_test_users():
    """Create test users"""
    test_users = [
        {'username': 'user1', 'password': 'user123456', 'nickname': '测试用户1'},
        {'username': 'user2', 'password': 'user123456', 'nickname': '测试用户2'},
        {'username': 'user3', 'password': 'user123456', 'nickname': '测试用户3'},
    ]
    
    for user_data in test_users:
        if not User.objects.filter(username=user_data['username']).exists():
            user = User.objects.create_user(
                username=user_data['username'],
                password=user_data['password']
            )
            user.profile.nickname = user_data['nickname']
            user.profile.save()
            print(f"Test user created: {user_data['username']} / {user_data['password']}")


def create_sample_products():
    """Create sample WiFi products"""
    products = [
        {
            'name': 'AX6000 WiFi 6 路由器',
            'brand': '华为',
            'model': 'AX6',
            'price': 599.00,
            'description': '华为AX6000路由器，支持WiFi 6+技术，双频并发速率高达6000Mbps，覆盖面积可达200平方米。',
            'cover_image': '/media/products/huawei_ax6.jpg',
            'images': json.dumps(['/media/products/huawei_ax6_1.jpg', '/media/products/huawei_ax6_2.jpg']),
            'wifi_standard': 'wifi6',
            'frequency_band': 'dual',
            'max_speed': 6000,
            'coverage_area': 200,
            'max_devices': 128,
            'has_mesh': True,
            'has_wifi6': True,
            'features': json.dumps(['WiFi 6+', 'Mesh组网', '智能加速', '儿童上网保护']),
            'rating': 4.8,
            'review_count': 1256,
            'favorite_count': 3421,
            'sort_order': 100,
        },
        {
            'name': 'AX3000 双频路由器',
            'brand': '小米',
            'model': 'AX3000',
            'price': 299.00,
            'description': '小米AX3000路由器，支持WiFi 6技术，双频并发速率高达3000Mbps，性价比之选。',
            'cover_image': '/media/products/xiaomi_ax3000.jpg',
            'images': json.dumps(['/media/products/xiaomi_ax3000_1.jpg']),
            'wifi_standard': 'wifi6',
            'frequency_band': 'dual',
            'max_speed': 3000,
            'coverage_area': 150,
            'max_devices': 128,
            'has_mesh': True,
            'has_wifi6': True,
            'features': json.dumps(['WiFi 6', 'Mesh组网', '独立NPU', '游戏加速']),
            'rating': 4.6,
            'review_count': 2341,
            'favorite_count': 5678,
            'sort_order': 90,
        },
        {
            'name': 'Archer AX73',
            'brand': 'TP-Link',
            'model': 'AX73',
            'price': 499.00,
            'description': 'TP-Link Archer AX73，AX5400双频WiFi 6路由器，6根高增益天线，覆盖更广。',
            'cover_image': '/media/products/tplink_ax73.jpg',
            'images': json.dumps(['/media/products/tplink_ax73_1.jpg', '/media/products/tplink_ax73_2.jpg']),
            'wifi_standard': 'wifi6',
            'frequency_band': 'dual',
            'max_speed': 5400,
            'coverage_area': 180,
            'max_devices': 100,
            'has_mesh': True,
            'has_wifi6': True,
            'features': json.dumps(['WiFi 6', 'OneMesh', 'USB 3.0', '家长控制']),
            'rating': 4.5,
            'review_count': 876,
            'favorite_count': 2134,
            'sort_order': 80,
        },
        {
            'name': 'RT-AX86U Pro',
            'brand': '华硕',
            'model': 'AX86U Pro',
            'price': 1299.00,
            'description': '华硕RT-AX86U Pro，电竞级WiFi 6路由器，2.5G网口，游戏加速专属优化。',
            'cover_image': '/media/products/asus_ax86u.jpg',
            'images': json.dumps(['/media/products/asus_ax86u_1.jpg']),
            'wifi_standard': 'wifi6',
            'frequency_band': 'dual',
            'max_speed': 5700,
            'coverage_area': 200,
            'max_devices': 64,
            'has_mesh': True,
            'has_wifi6': True,
            'features': json.dumps(['WiFi 6', 'AiMesh', '2.5G网口', '游戏加速', 'AiProtection']),
            'rating': 4.9,
            'review_count': 432,
            'favorite_count': 1567,
            'sort_order': 95,
        },
        {
            'name': 'Nighthawk AX12',
            'brand': 'Netgear',
            'model': 'RAX120',
            'price': 2999.00,
            'description': 'Netgear Nighthawk AX12，旗舰级WiFi 6路由器，12流并发，极致性能。',
            'cover_image': '/media/products/netgear_ax12.jpg',
            'images': json.dumps(['/media/products/netgear_ax12_1.jpg']),
            'wifi_standard': 'wifi6',
            'frequency_band': 'dual',
            'max_speed': 6000,
            'coverage_area': 250,
            'max_devices': 100,
            'has_mesh': False,
            'has_wifi6': True,
            'features': json.dumps(['WiFi 6', '12流并发', '2.5G网口', '智能天线']),
            'rating': 4.7,
            'review_count': 156,
            'favorite_count': 789,
            'sort_order': 70,
        },
    ]
    
    for product_data in products:
        if not WiFiProduct.objects.filter(model=product_data['model']).exists():
            WiFiProduct.objects.create(**product_data)
            print(f"Product created: {product_data['brand']} {product_data['name']}")


def create_sample_comments():
    """Create sample comments"""
    users = User.objects.filter(is_staff=False)
    products = WiFiProduct.objects.all()
    
    if not users.exists() or not products.exists():
        print('No users or products found, skipping comments')
        return
    
    sample_comments = [
        {'content': '非常好用的路由器，信号覆盖很广，速度也很快！', 'rating': 5},
        {'content': '性价比很高，推荐购买。', 'rating': 4},
        {'content': '设置简单，APP很好用，满意！', 'rating': 5},
        {'content': '信号稳定，穿墙效果不错。', 'rating': 4},
        {'content': '外观漂亮，功能齐全，值得购买。', 'rating': 5},
    ]
    
    for product in products:
        for i, user in enumerate(users):
            if i < len(sample_comments):
                comment_data = sample_comments[i]
                if not Comment.objects.filter(user=user, product=product).exists():
                    Comment.objects.create(
                        user=user,
                        product=product,
                        content=comment_data['content'],
                        rating=comment_data['rating'],
                        status=Comment.Status.APPROVED
                    )
    
    print('Sample comments created')


def main():
    """Main function"""
    print('Starting data initialization...')
    create_admin_user()
    create_test_users()
    create_sample_products()
    create_sample_comments()
    print('Data initialization completed!')


if __name__ == '__main__':
    main()
