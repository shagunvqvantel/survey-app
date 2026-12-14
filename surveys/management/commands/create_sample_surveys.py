from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from surveys.models import Survey, Question, QuestionOption
from django.utils import timezone

class Command(BaseCommand):
    help = 'Create sample surveys for testing'

    def handle(self, *args, **options):
        try:
            admin_user = User.objects.get(email='admin@example.com')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('Admin user not found. Please create admin@example.com first.'))
            return

        # Survey 1: Employee Satisfaction
        survey1, created = Survey.objects.get_or_create(
            title='Employee Satisfaction Survey',
            created_by=admin_user,
            defaults={
                'description': 'Help us understand your satisfaction with your work environment and job satisfaction.',
                'status': 'active',
                'created_date': timezone.now(),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created: Employee Satisfaction Survey'))

            # Questions for Survey 1
            q1_data = [
                {
                    'text': 'How satisfied are you with your current role?',
                    'type': 'rating',
                    'options': ['Very Unsatisfied', 'Unsatisfied', 'Neutral', 'Satisfied', 'Very Satisfied']
                },
                {
                    'text': 'Do you feel adequately compensated?',
                    'type': 'multiple_choice',
                    'options': ['Yes', 'No', 'Somewhat']
                },
                {
                    'text': 'What aspects of your job do you enjoy most?',
                    'type': 'text',
                    'options': []
                },
                {
                    'text': 'How would you rate your manager?',
                    'type': 'rating',
                    'options': ['Poor', 'Below Average', 'Average', 'Good', 'Excellent']
                },
            ]

            for idx, q_data in enumerate(q1_data, 1):
                question, q_created = Question.objects.get_or_create(
                    survey=survey1,
                    question_text=q_data['text'],
                    defaults={'question_type': q_data['type'], 'order': idx}
                )
                if q_created:
                    for opt_idx, option_text in enumerate(q_data['options'], 1):
                        QuestionOption.objects.get_or_create(
                            question=question,
                            option_text=option_text,
                            defaults={'order': opt_idx}
                        )

        # Survey 2: Product Feedback
        survey2, created = Survey.objects.get_or_create(
            title='Product Feedback Survey',
            created_by=admin_user,
            defaults={
                'description': 'Your feedback helps us improve our products and services.',
                'status': 'active',
                'created_date': timezone.now(),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created: Product Feedback Survey'))

            q2_data = [
                {
                    'text': 'How likely are you to recommend this product?',
                    'type': 'rating',
                    'options': ['Very Unlikely', 'Unlikely', 'Neutral', 'Likely', 'Very Likely']
                },
                {
                    'text': 'Which features do you use most?',
                    'type': 'multiple_choice',
                    'options': ['Feature A', 'Feature B', 'Feature C', 'Feature D']
                },
                {
                    'text': 'Please share any additional feedback or suggestions.',
                    'type': 'text',
                    'options': []
                },
            ]

            for idx, q_data in enumerate(q2_data, 1):
                question, q_created = Question.objects.get_or_create(
                    survey=survey2,
                    question_text=q_data['text'],
                    defaults={'question_type': q_data['type'], 'order': idx}
                )
                if q_created:
                    for opt_idx, option_text in enumerate(q_data['options'], 1):
                        QuestionOption.objects.get_or_create(
                            question=question,
                            option_text=option_text,
                            defaults={'order': opt_idx}
                        )

        # Survey 3: Customer Experience
        survey3, created = Survey.objects.get_or_create(
            title='Customer Experience Survey',
            created_by=admin_user,
            defaults={
                'description': 'Tell us about your experience with our customer service team.',
                'status': 'active',
                'created_date': timezone.now(),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created: Customer Experience Survey'))

            q3_data = [
                {
                    'text': 'How would you rate our customer support?',
                    'type': 'rating',
                    'options': ['Poor', 'Fair', 'Good', 'Very Good', 'Excellent']
                },
                {
                    'text': 'Was your issue resolved on the first contact?',
                    'type': 'multiple_choice',
                    'options': ['Yes', 'No', 'Partially']
                },
                {
                    'text': 'How responsive was our support team?',
                    'type': 'rating',
                    'options': ['Very Slow', 'Slow', 'Average', 'Fast', 'Very Fast']
                },
            ]

            for idx, q_data in enumerate(q3_data, 1):
                question, q_created = Question.objects.get_or_create(
                    survey=survey3,
                    question_text=q_data['text'],
                    defaults={'question_type': q_data['type'], 'order': idx}
                )
                if q_created:
                    for opt_idx, option_text in enumerate(q_data['options'], 1):
                        QuestionOption.objects.get_or_create(
                            question=question,
                            option_text=option_text,
                            defaults={'order': opt_idx}
                        )

        self.stdout.write(self.style.SUCCESS('\n✅ Sample surveys created successfully!'))
        self.stdout.write(self.style.SUCCESS(f'3 surveys with 11 questions created.'))
