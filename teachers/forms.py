from django import forms

from students.forms import NameFieldsForm
from students.models import Course
from .models import Teacher


class TeacherForm(NameFieldsForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'type': 'email'}))
    department = forms.ChoiceField(
        label='Courses taught',
        choices=(),
        required=False,
        widget=forms.RadioSelect,
    )
    preview_id = forms.CharField(
        label='Teacher ID',
        required=False,
        disabled=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Teacher
        fields = ['first_name', 'middle_name', 'last_name', 'year_level_taught', 'department', 'email']
        widgets = {
            'year_level_taught': forms.Select(attrs={'class': 'form-select'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        course_names = list(Course.objects.order_by('name').values_list('name', flat=True))
        self.fields['department'].choices = [(name, name) for name in course_names]
        if self.instance and self.instance.pk:
            self.fields['department'].initial = next(
                (name.strip() for name in (self.instance.department or '').split(',') if name.strip()),
                '',
            )
            self.fields['preview_id'].initial = self.instance.teacher_id
        else:
            self.fields['preview_id'].initial = next_teacher_preview()

    def clean_department(self):
        return self.cleaned_data.get('department', '')

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if email.rsplit('@', 1)[-1].lower() != 'gmail.com':
            raise forms.ValidationError('Please enter a valid Gmail address ending in @gmail.com.')
        return email


def next_teacher_preview():
    from django.db import transaction
    with transaction.atomic():
        last = Teacher.objects.select_for_update().filter(
            teacher_id__startswith='23-TC-'
        ).order_by('-teacher_id').first()
        number = int(last.teacher_id.rsplit('-', 1)[1]) + 1 if last else 1
        return f'23-TC-{number:04d}'
