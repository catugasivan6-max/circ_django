from django import forms
from .models import Course, Student, Teacher


class NameFieldsForm(forms.ModelForm):
    first_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control', 'minlength': 2}))
    middle_name = forms.CharField(required=False, min_length=2, widget=forms.TextInput(attrs={'class': 'form-control', 'minlength': 2}))
    last_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control', 'minlength': 2}))

    def clean_first_name(self):
        value = self.cleaned_data['first_name'].strip()
        if len(value) < 2:
            raise forms.ValidationError('First name must be at least 2 characters long.')
        return value

    def clean_last_name(self):
        value = self.cleaned_data['last_name'].strip()
        if len(value) < 2:
            raise forms.ValidationError('Last name must be at least 2 characters long.')
        return value

    def clean_middle_name(self):
        value = self.cleaned_data.get('middle_name', '').strip()
        if value and len(value) < 2:
            raise forms.ValidationError('Middle name must be at least 2 characters long when provided.')
        return value or None


class StudentForm(NameFieldsForm):
    course = forms.ChoiceField(label='Course', choices=(), widget=forms.Select(attrs={'class': 'form-select'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'type': 'email'}))
    preview_id = forms.CharField(label='Student ID', required=False, disabled=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Student
        fields = ['first_name', 'middle_name', 'last_name', 'age', 'year_level', 'course', 'email']
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 120}),
            'year_level': forms.Select(attrs={'class': 'form-select'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['age'].min_value = 1
        self.fields['age'].max_value = 120
        self.fields['course'].choices = [('', 'Select a course')] + [
            (course.name, course.name) for course in Course.objects.order_by('name')
        ]
        if self.instance and self.instance.pk:
            self.fields['preview_id'].initial = self.instance.student_id
        else:
            from .models import next_public_id
            self.fields['preview_id'].initial = next_public_id('SC', Student, 'student_id')

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if email.rsplit('@', 1)[-1].lower() != 'gmail.com':
            raise forms.ValidationError('Please enter a valid Gmail address ending in @gmail.com.')
        return email


class TeacherForm(NameFieldsForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'type': 'email'}))
    department = forms.ChoiceField(
        label='Courses taught',
        choices=(),
        required=False,
        widget=forms.RadioSelect,
    )
    preview_id = forms.CharField(label='Teacher ID', required=False, disabled=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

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
            # Older records may contain multiple courses; keep one selected in
            # the single-choice form and let the user choose a replacement.
            self.fields['department'].initial = next(
                (name.strip() for name in (self.instance.department or '').split(',') if name.strip()),
                '',
            )
            self.fields['preview_id'].initial = self.instance.teacher_id
        else:
            from .models import next_public_id
            self.fields['preview_id'].initial = next_public_id('TC', Teacher, 'teacher_id')

    def clean_department(self):
        return self.cleaned_data.get('department', '')

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if email.rsplit('@', 1)[-1].lower() != 'gmail.com':
            raise forms.ValidationError('Please enter a valid Gmail address ending in @gmail.com.')
        return email


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}
