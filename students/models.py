from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction


YEAR_LEVELS = [(1, 'First year'), (2, 'Second year'), (3, 'Third year'), (4, 'Fourth year')]


def next_public_id(prefix, model):
    year = '23'
    stem = f'{year}-{prefix}-'
    with transaction.atomic():
        last = model.objects.select_for_update().filter(public_id__startswith=stem).order_by('-public_id').first()
        number = int(last.public_id.rsplit('-', 1)[1]) + 1 if last else 1
        return f'{stem}{number:04d}'


class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    public_id = models.CharField(max_length=20, unique=True, blank=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    year_level = models.PositiveSmallIntegerField(choices=YEAR_LEVELS)
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='students')
    email = models.EmailField(default='example@email.com')

    def save(self, *args, **kwargs):
        if not self.public_id:
            self.public_id = next_public_id('SC', type(self))
        self.middle_name = self.middle_name.strip() or None if self.middle_name is not None else None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)

    def __str__(self):
        return self.full_name


class Teacher(models.Model):
    public_id = models.CharField(max_length=20, unique=True, blank=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    year_level_taught = models.PositiveSmallIntegerField(choices=YEAR_LEVELS)
    courses = models.ManyToManyField(Course, blank=True, related_name='teachers')
    email = models.EmailField()

    def save(self, *args, **kwargs):
        if not self.public_id:
            self.public_id = next_public_id('TC', type(self))
        self.middle_name = self.middle_name.strip() or None if self.middle_name is not None else None
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return ' '.join(part for part in (self.first_name, self.middle_name, self.last_name) if part)

    def __str__(self):
        return self.full_name
