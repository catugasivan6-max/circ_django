from django import forms
from .models import Course, Student, Teacher


class NameFieldsForm(forms.ModelForm):
    first_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))
    middle_name = forms.CharField(required=False, min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))

    def clean_middle_name(self):
        value = self.cleaned_data.get('middle_name', '').strip()
        return value or None


class StudentForm(NameFieldsForm):
    course = forms.ChoiceField(label='Course', choices=(), widget=forms.Select(attrs={'class': 'form-select'}))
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


class TeacherForm(NameFieldsForm):
    department = forms.MultipleChoiceField(
        label='Courses taught',
        choices=(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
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
            self.fields['department'].initial = [
                name.strip() for name in (self.instance.department or '').split(',') if name.strip()
            ]
            self.fields['preview_id'].initial = self.instance.teacher_id
        else:
            from .models import next_public_id
            self.fields['preview_id'].initial = next_public_id('TC', Teacher, 'teacher_id')

    def clean_department(self):
        return ', '.join(self.cleaned_data.get('department', []))


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}
