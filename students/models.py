from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction


YEAR_LEVELS = [(1, 'First year'), (2, 'Second year'), (3, 'Third year'), (4, 'Fourth year')]


def next_public_id(prefix, model, field_name):
    year = '23'
    stem = f'{year}-{prefix}-'
    with transaction.atomic():
        last = model.objects.select_for_update().filter(**{f'{field_name}__startswith': stem}).order_by(f'-{field_name}').first()
        current_id = getattr(last, field_name) if last else None
        number = int(current_id.rsplit('-', 1)[1]) + 1 if current_id else 1
        return f'{stem}{number:04d}'


class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='students')
    email = models.EmailField(default='example@email.com')
    year_level = models.PositiveSmallIntegerField(choices=YEAR_LEVELS)
    student_id = models.CharField(max_length=20, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = next_public_id('SC', type(self), 'student_id')
        self.middle_name = self.middle_name.strip() or None if self.middle_name is not None else None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)

    def __str__(self):
        return self.full_name


class Teacher(models.Model):
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    courses = models.ManyToManyField(Course, blank=True, related_name='teachers')
    email = models.EmailField()
    teacher_id = models.CharField(max_length=20, unique=True, blank=True)
    year_level_taught = models.PositiveSmallIntegerField(choices=YEAR_LEVELS)

    def save(self, *args, **kwargs):
        if not self.teacher_id:
            self.teacher_id = next_public_id('TC', type(self), 'teacher_id')
        self.middle_name = self.middle_name.strip() or None if self.middle_name is not None else None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)

    def __str__(self):
        return self.full_name
