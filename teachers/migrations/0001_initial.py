from django.db import migrations, models


def copy_teachers(apps, schema_editor):
    OldTeacher = apps.get_model('students', 'Teacher')
    NewTeacher = apps.get_model('teachers', 'Teacher')
    db = schema_editor.connection.alias
    for teacher in OldTeacher.objects.using(db).all().iterator():
        NewTeacher.objects.using(db).create(
            first_name=teacher.first_name,
            middle_name=teacher.middle_name,
            last_name=teacher.last_name,
            department=teacher.department,
            email=teacher.email,
            teacher_id=teacher.teacher_id,
            year_level_taught=teacher.year_level_taught,
        )


def copy_teachers_back(apps, schema_editor):
    OldTeacher = apps.get_model('students', 'Teacher')
    NewTeacher = apps.get_model('teachers', 'Teacher')
    db = schema_editor.connection.alias
    for teacher in NewTeacher.objects.using(db).all().iterator():
        OldTeacher.objects.using(db).update_or_create(
            pk=teacher.pk,
            defaults={
                'first_name': teacher.first_name,
                'middle_name': teacher.middle_name,
                'last_name': teacher.last_name,
                'department': teacher.department,
                'email': teacher.email,
                'teacher_id': teacher.teacher_id,
                'year_level_taught': teacher.year_level_taught,
            },
        )


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('students', '0008_text_course_columns'),
    ]

    operations = [
        migrations.CreateModel(
            name='Teacher',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(max_length=100)),
                ('middle_name', models.CharField(blank=True, max_length=100, null=True)),
                ('last_name', models.CharField(max_length=100)),
                ('department', models.CharField(blank=True, max_length=100)),
                ('email', models.EmailField(max_length=254)),
                ('teacher_id', models.CharField(blank=True, max_length=20, unique=True)),
                ('year_level_taught', models.PositiveSmallIntegerField(choices=[(1, 'First year'), (2, 'Second year'), (3, 'Third year'), (4, 'Fourth year')])),
            ],
        ),
        migrations.RunPython(copy_teachers, copy_teachers_back),
    ]
