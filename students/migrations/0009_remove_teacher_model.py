from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('students', '0008_text_course_columns'),
        ('teachers', '0001_initial'),
    ]

    operations = [
        migrations.DeleteModel(
            name='Teacher',
        ),
    ]
