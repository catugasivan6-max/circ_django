from django.db import migrations


def set_student_id_prefix(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    db = schema_editor.connection.alias
    for student in Student.objects.using(db).all().iterator():
        if student.public_id:
            suffix = student.public_id.rsplit('-', 1)[-1]
            desired = f'23-SC-{suffix}'
            if student.public_id != desired:
                student.public_id = desired
                student.save(using=db, update_fields=['public_id'])


class Migration(migrations.Migration):
    dependencies = [('students', '0003_management')]
    operations = [migrations.RunPython(set_student_id_prefix, migrations.RunPython.noop)]
