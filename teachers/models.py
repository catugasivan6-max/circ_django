from django.db import models, transaction

from students.models import YEAR_LEVELS


def next_teacher_id():
    with transaction.atomic():
        last = Teacher.objects.select_for_update().filter(
            teacher_id__startswith='23-TC-'
        ).order_by('-teacher_id').first()
        number = int(last.teacher_id.rsplit('-', 1)[1]) + 1 if last else 1
        return f'23-TC-{number:04d}'


class Teacher(models.Model):
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    email = models.EmailField()
    teacher_id = models.CharField(max_length=20, unique=True, blank=True)
    year_level_taught = models.PositiveSmallIntegerField(choices=YEAR_LEVELS)

    def save(self, *args, **kwargs):
        if not self.teacher_id:
            self.teacher_id = next_teacher_id()
        self.middle_name = self.middle_name.strip() or None if self.middle_name is not None else None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)

    def __str__(self):
        return self.full_name
