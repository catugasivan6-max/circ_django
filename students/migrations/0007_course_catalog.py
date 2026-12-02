from django.db import migrations, models
import django.db.models.deletion


def link_text_courses(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    db = schema_editor.connection.alias

    def get_course(name):
        name = (name or '').strip()
        if not name:
            return None
        return Course.objects.using(db).get_or_create(name=name[:100])[0]

    for student in Student.objects.using(db).all().iterator():
        course = get_course(student.course)
        if course:
            student.course_ref_id = course.pk
            student.save(using=db, update_fields=['course_ref'])

    for teacher in Teacher.objects.using(db).all().iterator():
        names = [name.strip() for name in (teacher.department or '').split(',') if name.strip()]
        courses = [course for name in names if (course := get_course(name))]
        teacher.courses.set(courses)


def flatten_course_links(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    db = schema_editor.connection.alias

    for student in Student.objects.using(db).all().iterator():
        course = student.course_ref
        student.course = course.name if course else ''
        student.save(using=db, update_fields=['course'])

    for teacher in Teacher.objects.using(db).all().iterator():
        teacher.department = ', '.join(
            teacher.courses.using(db).order_by('name').values_list('name', flat=True)
        )
        teacher.save(using=db, update_fields=['department'])


class Migration(migrations.Migration):
    dependencies = [('students', '0006_flat_course_fields')]

    operations = [
        migrations.CreateModel(
            name='Course',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
            ],
        ),
        migrations.AddField(
            model_name='student',
            name='course_ref',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course'),
        ),
        migrations.AddField(
            model_name='teacher',
            name='courses',
            field=models.ManyToManyField(blank=True, related_name='teachers', to='students.course'),
        ),
        migrations.RunPython(link_text_courses, flatten_course_links),
        migrations.RemoveField(model_name='student', name='course'),
        migrations.RenameField(model_name='student', old_name='course_ref', new_name='course'),
        migrations.AlterField(
            model_name='student',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course'),
        ),
        migrations.RemoveField(model_name='teacher', name='department'),
    ]
