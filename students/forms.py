from django import forms
from .models import Student, Teacher


class NameFieldsForm(forms.ModelForm):
    first_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))
    middle_name = forms.CharField(required=False, min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(min_length=2, widget=forms.TextInput(attrs={'class': 'form-control'}))

    def clean_middle_name(self):
        value = self.cleaned_data.get('middle_name', '').strip()
        return value or None


class StudentForm(NameFieldsForm):
    preview_id = forms.CharField(label='Student ID', required=False, disabled=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Student
        fields = ['first_name', 'middle_name', 'last_name', 'age', 'year_level', 'course', 'email']
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 120}),
            'year_level': forms.Select(attrs={'class': 'form-select'}),
            'course': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. BSIT'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['age'].min_value = 1
        self.fields['age'].max_value = 120
        if self.instance and self.instance.pk:
            self.fields['preview_id'].initial = self.instance.student_id
        else:
            from .models import next_public_id
            self.fields['preview_id'].initial = next_public_id('SC', Student, 'student_id')


class TeacherForm(NameFieldsForm):
    preview_id = forms.CharField(label='Teacher ID', required=False, disabled=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Teacher
        fields = ['first_name', 'middle_name', 'last_name', 'department', 'email', 'year_level_taught']
        labels = {'department': 'Department / taught course'}
        widgets = {
            'year_level_taught': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. BSIT'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['preview_id'].initial = self.instance.teacher_id
        else:
            from .models import next_public_id
            self.fields['preview_id'].initial = next_public_id('TC', Teacher, 'teacher_id')
