from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('core','0002_userprofile_terms_accepted_at'), ('packages','0002_alter_destination_options_and_more'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Wishlist', fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('created_at',models.DateTimeField(auto_now_add=True)),('user',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to=settings.AUTH_USER_MODEL)),('package',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to='packages.tourpackage'))],options={'constraints':[models.UniqueConstraint(fields=('user','package'),name='unique_user_package_wish')]}),
        migrations.CreateModel(name='Feedback', fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('rating',models.PositiveSmallIntegerField()),('message',models.CharField(max_length=2000)),('created_at',models.DateTimeField(auto_now_add=True)),('user',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to=settings.AUTH_USER_MODEL))],options={'constraints':[models.CheckConstraint(condition=models.Q(rating__gte=1,rating__lte=5),name='feedback_rating_1_5')]}),
        migrations.CreateModel(name='AuditEvent',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('department',models.CharField(max_length=20)),('record_id',models.PositiveBigIntegerField()),('action',models.CharField(max_length=30)),('created_at',models.DateTimeField(auto_now_add=True)),('actor',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL))]),
    ]
