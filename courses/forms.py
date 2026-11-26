from django import forms
from .models import Course

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'course_code', 'title', 'instructor', 'category', 'description',
            'prerequisites', 'duration', 'start_date', 'end_date',
            'enrollment_deadline', 'image', 'status'
        ]
        widgets = {
            'course_code': forms.TextInput(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'instructor': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'prerequisites': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'duration': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'enrollment_deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned = super().clean()
        start, end, deadline = cleaned.get('start_date'), cleaned.get('end_date'), cleaned.get('enrollment_deadline')
        if start and end and end < start:
            self.add_error('end_date', 'End date must be on or after the start date.')
        if deadline and end and deadline > end:
            self.add_error('enrollment_deadline', 'Enrollment deadline cannot be after the course end date.')
        return cleaned
