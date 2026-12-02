from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


def migrate_legacy_students(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    Course = apps.get_model('students', 'Course')
    db = schema_editor.connection.alias
    for student in Student.objects.using(db).all().iterator():
        parts = (student.jmm_name or '').split()
        student.first_name = parts[0] if parts else 'Unknown'
        student.middle_name = ' '.join(parts[1:-1]) or None
        student.last_name = parts[-1] if len(parts) > 1 else (parts[0] if parts else 'Unknown')
        course, _ = Course.objects.using(db).get_or_create(name=(student.jmm_course or 'Unassigned')[:100])
        student.course_id = course.pk
        student.age = max(1, min(120, student.jmm_age or 1))
        student.year_level = 1
        student.public_id = f'23-SC-{student.pk:04d}'
        student.save(using=db, update_fields=['first_name', 'middle_name', 'last_name', 'course', 'age', 'year_level', 'public_id'])


def reverse_legacy_students(apps, schema_editor):
    pass


def normalize_legacy_columns(apps, schema_editor):
    """Support the alternate orbit_* columns present in older project databases."""
    table = 'students_student'
    with schema_editor.connection.cursor() as cursor:
        columns = {column.name for column in schema_editor.connection.introspection.get_table_description(cursor, table)}
        for old, new in [('orbit_name', 'jmm_name'), ('orbit_age', 'jmm_age'), ('orbit_program', 'jmm_course'), ('orbit_contact', 'jmm_email')]:
            if old in columns and new not in columns:
                cursor.execute('ALTER TABLE %s RENAME COLUMN %s TO %s' % (
                    schema_editor.quote_name(table), schema_editor.quote_name(old), schema_editor.quote_name(new),
                ))
                columns.remove(old)
                columns.add(new)


class Migration(migrations.Migration):
    dependencies = [('students', '0002_student_jmm_email')]

    operations = [
        migrations.CreateModel(name='Course', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('name', models.CharField(max_length=100, unique=True))]),
        migrations.CreateModel(name='Teacher', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('public_id', models.CharField(blank=True, max_length=20, unique=True)), ('first_name', models.CharField(max_length=100)), ('middle_name', models.CharField(blank=True, max_length=100, null=True)), ('last_name', models.CharField(max_length=100)), ('year_level_taught', models.PositiveSmallIntegerField(choices=[(1, 'First year'), (2, 'Second year'), (3, 'Third year'), (4, 'Fourth year')])), ('email', models.EmailField(max_length=254))]),
        migrations.RunPython(normalize_legacy_columns, migrations.RunPython.noop),
        migrations.AddField(model_name='student', name='public_id', field=models.CharField(blank=True, max_length=20, unique=True, null=True)),
        migrations.AddField(model_name='student', name='first_name', field=models.CharField(max_length=100, null=True)),
        migrations.AddField(model_name='student', name='middle_name', field=models.CharField(blank=True, max_length=100, null=True)),
        migrations.AddField(model_name='student', name='last_name', field=models.CharField(max_length=100, null=True)),
        migrations.AddField(model_name='student', name='age', field=models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(120)]), preserve_default=False),
        migrations.AddField(model_name='student', name='year_level', field=models.PositiveSmallIntegerField(choices=[(1, 'First year'), (2, 'Second year'), (3, 'Third year'), (4, 'Fourth year')], default=1), preserve_default=False),
        migrations.AddField(model_name='student', name='course', field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course')),
        migrations.RunPython(migrate_legacy_students, reverse_legacy_students),
        migrations.RemoveField(model_name='student', name='jmm_name'),
        migrations.RemoveField(model_name='student', name='jmm_age'),
        migrations.RemoveField(model_name='student', name='jmm_course'),
        migrations.AlterField(model_name='student', name='public_id', field=models.CharField(blank=True, max_length=20, unique=True)),
        migrations.AlterField(model_name='student', name='first_name', field=models.CharField(max_length=100)),
        migrations.AlterField(model_name='student', name='last_name', field=models.CharField(max_length=100)),
        migrations.AlterField(model_name='student', name='course', field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course')),
        migrations.RenameField(model_name='student', old_name='jmm_email', new_name='email'),
    ]
