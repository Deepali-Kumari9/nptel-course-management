from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from courses.models import Course

class Command(BaseCommand):
    help = 'Create sample NPTEL courses for local demonstration.'

    def handle(self, *args, **options):
        today = timezone.localdate()
        samples = [
            ('NPTEL26-CS101', 'Programming, Data Structures and Algorithms', 'Prof. S. K. Nandi', Course.Category.CS, Course.Duration.TWELVE_WEEKS),
            ('NPTEL26-AI201', 'Introduction to Machine Learning', 'Prof. P. S. Sastry', Course.Category.AI_DS, Course.Duration.EIGHT_WEEKS),
            ('NPTEL26-CS205', 'Database Management Systems', 'Prof. S. Sudarshan', Course.Category.CS, Course.Duration.EIGHT_WEEKS),
            ('NPTEL26-EC110', 'Digital Circuits and Systems', 'Prof. A. K. Sharma', Course.Category.ECE, Course.Duration.FOUR_WEEKS),
            ('NPTEL26-MA120', 'Discrete Mathematics', 'Prof. R. K. Sharma', Course.Category.MATH_SCI, Course.Duration.EIGHT_WEEKS),
            ('NPTEL26-MG150', 'Project Management', 'Prof. M. P. Jaiswal', Course.Category.MGMT_HUM, Course.Duration.FOUR_WEEKS),
        ]
        created = 0
        for code, title, instructor, category, duration in samples:
            start = today + timedelta(days=20 + created * 7)
            weeks = int(duration.split()[0])
            obj, was_created = Course.objects.get_or_create(
                course_code=code,
                defaults={
                    'title': title, 'instructor': instructor, 'category': category,
                    'description': f'This demonstration course introduces key concepts in {title.lower()}. Explore the syllabus, learn through structured weekly modules, and complete assessments to strengthen your understanding.',
                    'prerequisites': 'Basic undergraduate-level knowledge is recommended.',
                    'duration': duration, 'start_date': start,
                    'end_date': start + timedelta(weeks=weeks),
                    'enrollment_deadline': start - timedelta(days=3),
                    'status': Course.Status.OPEN,
                }
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f'Sample course setup complete. {created} new courses added.'))
