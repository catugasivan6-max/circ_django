from django.db import migrations, models
import django.db.models.deletion


def copy_names_to_text_fields(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    Course = apps.get_model('students', 'Course')
    db = schema_editor.connection.alias

    for student in Student.objects.using(db).all().iterator():
        name = Course.objects.using(db).filter(
            pk=student.course_id,
        ).values_list('name', flat=True).first()
        student.course_text = name or 'Unassigned'
        student.save(using=db, update_fields=['course_text'])

    for teacher in Teacher.objects.using(db).all().iterator():
        names = teacher.courses.using(db).order_by('name').values_list('name', flat=True)
        teacher.department = ', '.join(names)
        teacher.save(using=db, update_fields=['department'])


def restore_course_links(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    Course = apps.get_model('students', 'Course')
    db = schema_editor.connection.alias

    for student in Student.objects.using(db).all().iterator():
        name = (student.course_text or 'Unassigned').strip()
        course, _ = Course.objects.using(db).get_or_create(name=name[:100])
        student.course_id = course.pk
        student.save(using=db, update_fields=['course'])

    for teacher in Teacher.objects.using(db).all().iterator():
        names = [name.strip() for name in (teacher.department or '').split(',') if name.strip()]
        courses = [Course.objects.using(db).get_or_create(name=name[:100])[0] for name in names]
        teacher.courses.set(courses)


def arrange_postgres_columns(apps, schema_editor):
    connection = schema_editor.connection
    if connection.vendor != 'postgresql':
        return

    tables = {
        'students_student': (
            'first_name varchar(100) NOT NULL, '
            'middle_name varchar(100) NULL, '
            'last_name varchar(100) NOT NULL, '
            'age smallint NOT NULL CHECK (age >= 0), '
            'course varchar(100) NOT NULL, '
            'email varchar(254) NOT NULL, '
            'year_level smallint NOT NULL CHECK (year_level >= 0), '
            'student_id varchar(20) NOT NULL UNIQUE',
            'first_name, middle_name, last_name, age, course, email, year_level, student_id',
        ),
        'students_teacher': (
            'first_name varchar(100) NOT NULL, '
            'middle_name varchar(100) NULL, '
            'last_name varchar(100) NOT NULL, '
            'department varchar(100) NOT NULL, '
            'email varchar(254) NOT NULL, '
            'teacher_id varchar(20) NOT NULL UNIQUE, '
            'year_level_taught smallint NOT NULL CHECK (year_level_taught >= 0)',
            'first_name, middle_name, last_name, department, email, teacher_id, year_level_taught',
        ),
    }

    with connection.cursor() as cursor:
        for table, (columns_sql, columns) in tables.items():
            rebuilt = f'{table}_reordered'
            cursor.execute(
                f'CREATE TABLE {schema_editor.quote_name(rebuilt)} '
                f'(id BIGSERIAL PRIMARY KEY, {columns_sql})'
            )
            cursor.execute(
                f'INSERT INTO {schema_editor.quote_name(rebuilt)} (id, {columns}) '
                f'SELECT id, {columns} FROM {schema_editor.quote_name(table)} ORDER BY id'
            )
            cursor.execute(f'DROP TABLE {schema_editor.quote_name(table)}')
            cursor.execute(
                f'ALTER TABLE {schema_editor.quote_name(rebuilt)} '
                f'RENAME TO {schema_editor.quote_name(table)}'
            )
            cursor.execute(
                f'ALTER SEQUENCE {schema_editor.quote_name(f"{rebuilt}_id_seq")} '
                f'RENAME TO {schema_editor.quote_name(f"{table}_id_seq")}'
            )
            cursor.execute(
                "SELECT setval(pg_get_serial_sequence(%s, 'id'), "
                f"COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM {schema_editor.quote_name(table)}",
                [table],
            )


class Migration(migrations.Migration):
    dependencies = [('students', '0007_course_catalog')]

    operations = [
        migrations.AddField(
            model_name='student',
            name='course_text',
            field=models.CharField(max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='teacher',
            name='department',
            field=models.CharField(blank=True, default='', max_length=100),
            preserve_default=False,
        ),
        migrations.RunPython(copy_names_to_text_fields, restore_course_links),
        migrations.RemoveField(model_name='teacher', name='courses'),
        migrations.RemoveField(model_name='student', name='course'),
        migrations.RenameField(model_name='student', old_name='course_text', new_name='course'),
        migrations.AlterField(
            model_name='student',
            name='course',
            field=models.CharField(max_length=100),
        ),
        migrations.RunPython(arrange_postgres_columns, migrations.RunPython.noop),
    ]
