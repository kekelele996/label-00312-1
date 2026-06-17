from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='BrowseHistory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='首次浏览时间')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='最近浏览时间')),
                ('product', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='browse_histories', to='products.wifiproduct', verbose_name='产品')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='browse_histories', to=settings.AUTH_USER_MODEL, verbose_name='用户')),
            ],
            options={
                'verbose_name': '浏览足迹',
                'verbose_name_plural': '浏览足迹',
                'db_table': 'browse_history',
                'ordering': ['-updated_at'],
                'unique_together': {('user', 'product')},
            },
        ),
    ]
