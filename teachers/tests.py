from django.test import TestCase

from .models import Teacher


class TeacherModelTests(TestCase):
    def test_teacher_receives_public_id(self):
        teacher = Teacher.objects.create(
            first_name='Ada',
            last_name='Lovelace',
            email='ada@gmail.com',
            year_level_taught=1,
        )
        self.assertTrue(teacher.teacher_id.startswith('23-TC-'))
