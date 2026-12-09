from django.contrib import messages
from django.db.models import Q
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm, StudentForm, TeacherForm
from .models import Course, Student, Teacher


def dashboard(request):
    courses = list(Course.objects.order_by('name'))
    for course in courses:
        course.student_count = Student.objects.filter(course=course.name).count()
    courses.sort(key=lambda course: (-course.student_count, course.name.lower()))
    return render(request, 'dashboard.html', {
        'student_count': Student.objects.count(),
        'teacher_count': Teacher.objects.count(),
        'course_count': Course.objects.count(),
        'recent_students': Student.objects.order_by('-pk')[:5],
        'courses': courses[:6],
    })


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


def course_list(request):
    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course added successfully.')
        return redirect('course_list')
    courses = list(Course.objects.order_by('name'))
    for course in courses:
        course.student_count = Student.objects.filter(course=course.name).count()
        course.teacher_count = sum(
            course.name in [name.strip() for name in (teacher.department or '').split(',')]
            for teacher in Teacher.objects.only('department')
        )
    return render(request, 'course_list.html', {'courses': courses, 'form': form})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    teachers = [
        teacher for teacher in Teacher.objects.order_by('last_name', 'first_name')
        if course.name in [name.strip() for name in (teacher.department or '').split(',')]
    ]
    return render(request, 'course_detail.html', {
        'course': course,
        'students': Student.objects.filter(course=course.name).order_by('last_name', 'first_name'),
        'teachers': teachers,
    })


def course_form(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        old_name = course.name
        new_name = form.cleaned_data['name']
        with transaction.atomic():
            form.save()
            Student.objects.filter(course=old_name).update(course=new_name)
            for teacher in Teacher.objects.exclude(department='').only('pk', 'department'):
                names = [name.strip() for name in teacher.department.split(',')]
                if old_name in names:
                    teacher.department = ', '.join(new_name if name == old_name else name for name in names)
                    teacher.save(update_fields=['department'])
        messages.success(request, 'Course updated successfully.')
        return redirect('course_list')
    return render(request, 'record_form.html', {'form': form, 'title': 'Edit course', 'cancel_url': 'course_list'})


def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    student_count = Student.objects.filter(course=course.name).count()
    teacher_count = sum(
        course.name in [name.strip() for name in (teacher.department or '').split(',')]
        for teacher in Teacher.objects.only('department')
    )
    if request.method == 'POST':
        if student_count or teacher_count:
            messages.error(
                request,
                f'Cannot delete {course.name}: {student_count} student(s) and '
                f'{teacher_count} teacher(s) are assigned. Remove this course from '
                'their records first, then try again.',
            )
        else:
            course.delete()
            messages.success(request, 'Course deleted.')
        return redirect('course_list')
    return render(request, 'confirm_delete.html', {
        'object': course,
        'display_name': course.name,
        'kind': 'course',
        'cancel_url': 'course_list',
        'student_count': student_count,
        'teacher_count': teacher_count,
    })


