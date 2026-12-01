from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('companies', '0002_companyprofile'),
    ]

    operations = [
        migrations.DeleteModel(name='CompanyProfile'),
    ]
