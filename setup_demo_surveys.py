#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'survey_platform.settings')
django.setup()

from django.contrib.auth.models import User
from surveys.models import Survey, Question, QuestionOption

# Get or create admin user
admin = User.objects.filter(username='admin').first()
if not admin:
    admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Admin user created")

# Delete existing demo surveys if any
Survey.objects.filter(title__startswith='Demo Survey').delete()

# Create Demo Survey 1: Customer Satisfaction
survey1 = Survey.objects.create(
    title='Demo Survey - Customer Satisfaction',
    description='Measure customer satisfaction with our services',
    created_by=admin,
    status='active'
)

# Question 1: Satisfaction Rating
q1 = Question.objects.create(
    survey=survey1,
    question_text='How satisfied are you with our customer service?',
    question_type='rating',
    order=1,
    is_required=True,
    max_options=5
)

# Question 2: Recommendation
q2 = Question.objects.create(
    survey=survey1,
    question_text='Would you recommend our services to others?',
    question_type='multiple_choice',
    order=2,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q2, option_text='Yes, definitely', order=1)
QuestionOption.objects.create(question=q2, option_text='Maybe', order=2)
QuestionOption.objects.create(question=q2, option_text='No', order=3)

# Question 3: Product Quality
q3 = Question.objects.create(
    survey=survey1,
    question_text='Rate the quality of our product',
    question_type='multiple_choice',
    order=3,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q3, option_text='Excellent', order=1)
QuestionOption.objects.create(question=q3, option_text='Good', order=2)
QuestionOption.objects.create(question=q3, option_text='Needs Improvement', order=3)

# Question 4: Feedback
q4 = Question.objects.create(
    survey=survey1,
    question_text='Please share any additional feedback',
    question_type='text',
    order=4,
    is_required=False,
    max_options=1
)

print(f"✓ Created: {survey1.title} with {survey1.questions.count()} questions")

# Create Demo Survey 2: Product Feedback
survey2 = Survey.objects.create(
    title='Demo Survey - Product Feedback',
    description='Collect feedback on our latest product release',
    created_by=admin,
    status='active'
)

# Question 1: Usage Frequency
q5 = Question.objects.create(
    survey=survey2,
    question_text='How often do you use our product?',
    question_type='multiple_choice',
    order=1,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q5, option_text='Daily', order=1)
QuestionOption.objects.create(question=q5, option_text='Weekly', order=2)
QuestionOption.objects.create(question=q5, option_text='Monthly or Less', order=3)

# Question 2: Feature Satisfaction
q6 = Question.objects.create(
    survey=survey2,
    question_text='Are you satisfied with the new features?',
    question_type='multiple_choice',
    order=2,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q6, option_text='Very Satisfied', order=1)
QuestionOption.objects.create(question=q6, option_text='Satisfied', order=2)
QuestionOption.objects.create(question=q6, option_text='Dissatisfied', order=3)

# Question 3: Performance Rating
q7 = Question.objects.create(
    survey=survey2,
    question_text='Rate the product performance',
    question_type='rating',
    order=3,
    is_required=True,
    max_options=5
)

# Question 4: Improvement Suggestions
q8 = Question.objects.create(
    survey=survey2,
    question_text='What features would you like to see?',
    question_type='text',
    order=4,
    is_required=False,
    max_options=1
)

print(f"✓ Created: {survey2.title} with {survey2.questions.count()} questions")

# Create Demo Survey 3: Employee Engagement
survey3 = Survey.objects.create(
    title='Demo Survey - Employee Engagement',
    description='Assess employee satisfaction and engagement levels',
    created_by=admin,
    status='active'
)

# Question 1: Work Environment
q9 = Question.objects.create(
    survey=survey3,
    question_text='How would you rate your work environment?',
    question_type='multiple_choice',
    order=1,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q9, option_text='Excellent', order=1)
QuestionOption.objects.create(question=q9, option_text='Good', order=2)
QuestionOption.objects.create(question=q9, option_text='Fair', order=3)

# Question 2: Career Growth
q10 = Question.objects.create(
    survey=survey3,
    question_text='Do you see career growth opportunities?',
    question_type='multiple_choice',
    order=2,
    is_required=True,
    max_options=3
)

QuestionOption.objects.create(question=q10, option_text='Yes', order=1)
QuestionOption.objects.create(question=q10, option_text='Somewhat', order=2)
QuestionOption.objects.create(question=q10, option_text='No', order=3)

# Question 3: Job Satisfaction
q11 = Question.objects.create(
    survey=survey3,
    question_text='Rate your overall job satisfaction',
    question_type='rating',
    order=3,
    is_required=True,
    max_options=5
)

# Question 4: Additional Comments
q12 = Question.objects.create(
    survey=survey3,
    question_text='Any additional comments about your workplace?',
    question_type='text',
    order=4,
    is_required=False,
    max_options=1
)

print(f"✓ Created: {survey3.title} with {survey3.questions.count()} questions")

print("\n✅ Demo surveys setup complete!")
print(f"Total surveys created: 3")
print(f"Total questions created: 12")
print("\nAdmin can now edit these surveys to change max_options (default is 3)")
print("All demo multiple_choice questions have exactly 3 options")
