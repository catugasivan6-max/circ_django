from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, TeacherForm
from .models import Student, Teacher


def student_list(request):
    query = request.GET.get('q', '').strip()
    students = Student.objects.order_by('last_name', 'first_name')
    if query:
        students = students.filter(Q(first_name__icontains=query) | Q(middle_name__icontains=query) | Q(last_name__icontains=query) | Q(student_id__icontains=query) | Q(course__icontains=query))
    return render(request, 'student_list.html', {'students': students, 'query': query})


def student_form(request, pk=None):
    student = get_object_or_404(Student, pk=pk) if pk else None
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Student saved successfully.')
        return redirect('student_list')
    return render(request, 'record_form.html', {'form': form, 'title': 'Edit student' if student else 'Add student', 'cancel_url': 'student_list'})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted.')
        return redirect('student_list')
    return render(request, 'confirm_delete.html', {
        'object': student,
        'display_name': student.full_name,
        'kind': 'student',
        'cancel_url': 'student_list',
    })


def teacher_list(request):
    query = request.GET.get('q', '').strip()
    teachers = Teacher.objects.order_by('last_name', 'first_name')
    if query:
        teachers = teachers.filter(Q(first_name__icontains=query) | Q(middle_name__icontains=query) | Q(last_name__icontains=query) | Q(teacher_id__icontains=query) | Q(department__icontains=query))
    return render(request, 'teacher_list.html', {'teachers': teachers, 'query': query})


def teacher_form(request, pk=None):
    teacher = get_object_or_404(Teacher, pk=pk) if pk else None
    form = TeacherForm(request.POST or None, instance=teacher)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Teacher saved successfully.')
        return redirect('teacher_list')
    return render(request, 'record_form.html', {'form': form, 'title': 'Edit teacher' if teacher else 'Add teacher', 'cancel_url': 'teacher_list'})


def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.delete()
        messages.success(request, 'Teacher deleted.')
        return redirect('teacher_list')
    return render(request, 'confirm_delete.html', {
        'object': teacher,
        'display_name': teacher.full_name,
        'kind': 'teacher',
        'cancel_url': 'teacher_list',
    })


