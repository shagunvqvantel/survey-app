from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.urls import reverse
from django.db.models import Q, Count, Avg
from django.utils import timezone
from .models import Survey, Question, QuestionOption, Response, ResponseAnswer, SentimentAnalysis, SurveySummary
from .forms import SurveyForm, QuestionForm, ResponseAnswerForm
from accounts.models import UserProfile
from accounts.signals import ensure_admin_role_if_eligible
from ai_engine.egm_service import generate_survey_questions, analyze_sentiment
from ai_engine.survey_summary import SummaryError, generate_survey_summary, survey_snapshot
import logging
import json

logger = logging.getLogger(__name__)


def landing_view(request):
    """Landing page for public users"""
    if request.user.is_authenticated:
        return redirect('/dashboard/')
    return render(request, 'user/landing.html')


@login_required(login_url='login')
def dashboard_view(request):
    """Dashboard for authenticated users (admin or user)"""
    profile = ensure_admin_role_if_eligible(request.user)
    if profile is None:
        try:
            profile = request.user.userprofile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user, role='user')

    if profile.role == 'admin':
        return redirect('/surveys/admin/dashboard/')
    else:
        return redirect('/surveys/user/surveys/')


# ADMIN PORTAL

@login_required(login_url='login')
def admin_dashboard_view(request):
    """Admin dashboard"""
    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    surveys = Survey.objects.filter(created_by=request.user).order_by('-created_date')
    total_surveys = surveys.count()
    active_surveys = surveys.filter(status='active').count()

    # Get current survey (most recent active)
    current_survey = surveys.filter(status='active').first()

    # Overall analytics
    total_responses = Response.objects.filter(survey__created_by=request.user).count()

    context = {
        'total_surveys': total_surveys,
        'active_surveys': active_surveys,
        'total_responses': total_responses,
        'current_survey': current_survey,
        'surveys': surveys[:5],
    }
    return render(request, 'admin/dashboard.html', context)


@login_required(login_url='login')
def all_surveys_view(request):
    """View all surveys"""
    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    surveys = Survey.objects.filter(created_by=request.user).order_by('-created_date')
    total_surveys = surveys.count()
    active_surveys = surveys.filter(status='active').count()
    total_responses = Response.objects.filter(survey__created_by=request.user).count()

    context = {
        'total_surveys': total_surveys,
        'active_surveys': active_surveys,
        'total_responses': total_responses,
        'surveys': surveys,
    }
    return render(request, 'admin/all_surveys.html', context)


@login_required(login_url='login')
def create_survey_view(request):
    """Create new survey"""
    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to create surveys.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = SurveyForm(request.POST)
        if form.is_valid():
            survey = form.save(commit=False)
            survey.created_by = request.user
            survey.save()
            messages.success(request, 'Survey created successfully!')
            logger.info(f"Survey created: {survey.id} by {request.user.email}")
            return redirect('edit_survey', survey_id=survey.id)
    else:
        form = SurveyForm()

    return render(request, 'admin/create_survey.html', {'form': form})


@login_required(login_url='login')
def edit_survey_view(request, survey_id):
    """Edit survey and its questions"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to edit this survey.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = SurveyForm(request.POST, instance=survey)
        if form.is_valid():
            form.save()
            messages.success(request, 'Survey updated successfully!')
            logger.info(f"Survey updated: {survey.id}")
            return redirect('edit_survey', survey_id=survey.id)
    else:
        form = SurveyForm(instance=survey)

    questions = survey.questions.all()
    context = {
        'survey': survey,
        'form': form,
        'questions': questions,
    }
    return render(request, 'admin/edit_survey.html', context)


@login_required(login_url='login')
def add_question_view(request, survey_id):
    """Add question to survey"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        return JsonResponse({'error': 'Permission denied'}, status=403)

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.survey = survey
            question.order = survey.questions.count() + 1
            question.save()
            messages.success(request, 'Question added successfully!')
            logger.info(f"Question added to survey: {survey.id}")
            return redirect('edit_survey', survey_id=survey.id)
    else:
        form = QuestionForm()

    return render(request, 'admin/add_question.html', {'form': form, 'survey': survey})


@login_required(login_url='login')
def edit_question_view(request, question_id):
    """Edit question"""
    question = get_object_or_404(Question, id=question_id)
    survey = question.survey

    profile = request.user.userprofile
    if profile.role != 'admin' or survey.created_by != request.user:
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question updated successfully!')
            return redirect('edit_survey', survey_id=survey.id)
    else:
        form = QuestionForm(instance=question)

    # For multiple choice, get options
    options = question.options.all() if question.question_type == 'multiple_choice' else []

    context = {
        'form': form,
        'question': question,
        'survey': survey,
        'options': options,
    }
    return render(request, 'admin/edit_question.html', context)


@login_required(login_url='login')
def delete_question_view(request, question_id):
    """Delete question"""
    question = get_object_or_404(Question, id=question_id)
    survey = question.survey

    profile = request.user.userprofile
    if profile.role != 'admin' or survey.created_by != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)

    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted successfully!')
        logger.info(f"Question deleted: {question_id}")
        return redirect('edit_survey', survey_id=survey.id)

    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required(login_url='login')
def add_question_option_view(request, question_id):
    """Add option to multiple choice question"""
    question = get_object_or_404(Question, id=question_id)
    survey = question.survey

    profile = request.user.userprofile
    if profile.role != 'admin' or survey.created_by != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)

    if request.method == 'POST':
        option_text = request.POST.get('option_text')
        if option_text:
            current_options_count = question.options.count()
            if current_options_count >= question.max_options:
                return JsonResponse({
                    'error': f'Maximum {question.max_options} options allowed for this question'
                }, status=400)
            order = current_options_count + 1
            QuestionOption.objects.create(question=question, option_text=option_text, order=order)
            return JsonResponse({'success': True, 'option_text': option_text})

    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required(login_url='login')
def publish_survey_view(request, survey_id):
    """Publish survey"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')

    if survey.questions.count() == 0:
        messages.error(request, 'Please add at least one question before publishing.')
        return redirect('edit_survey', survey_id=survey.id)

    survey.status = 'active'
    survey.published_date = timezone.now()
    survey.save()
    messages.success(request, 'Survey published successfully!')
    logger.info(f"Survey published: {survey.id}")
    return redirect('survey_results', survey_id=survey.id)


@login_required(login_url='login')
def close_survey_view(request, survey_id):
    """Close survey"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')

    survey.status = 'closed'
    survey.save()
    messages.success(request, 'Survey closed successfully!')
    logger.info(f"Survey closed: {survey.id}")
    return redirect('admin_dashboard')


@login_required(login_url='login')
def survey_results_view(request, survey_id):
    """View survey results with tabs"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')

    tab = request.GET.get('tab', 'overview')
    responses = survey.responses.filter(is_complete=True)

    context = {
        'survey': survey,
        'tab': tab,
        'total_responses': responses.count(),
        'completion_rate': survey.completion_rate,
    }

    if tab == 'overview':
        # Overall stats
        context['total_responses'] = responses.count()
        context['completion_rate'] = survey.completion_rate
        context['sentiments'] = SentimentAnalysis.objects.filter(
            response__survey=survey
        ).values('sentiment').annotate(count=Count('id'))

    elif tab == 'question_analytics':
        # Question-wise analytics
        context['questions_data'] = []
        for question in survey.questions.all():
            answers = ResponseAnswer.objects.filter(question=question)
            context['questions_data'].append({
                'question': question,
                'answers': answers,
            })

    elif tab == 'sentiment':
        # Sentiment analysis results
        context['sentiments'] = SentimentAnalysis.objects.filter(
            response__survey=survey
        ).values('sentiment').annotate(count=Count('id'))
        summary = SurveySummary.objects.filter(survey=survey).first()
        context['survey_summary'] = summary
        if summary:
            _, snapshot_hash = survey_snapshot(survey)
            context['summary_stale'] = summary.snapshot_hash != snapshot_hash

    elif tab == 'open_text':
        # Text responses
        sentiment_filter = request.GET.get('sentiment', '')
        text_answers = ResponseAnswer.objects.filter(
            question__survey=survey,
            question__question_type='text'
        ).select_related('response', 'question')

        if sentiment_filter:
            text_answers = text_answers.filter(response__sentiment__sentiment=sentiment_filter)

        context['text_answers'] = text_answers
        context['sentiment_filter'] = sentiment_filter

    return render(request, 'admin/results.html', context)


@login_required(login_url='login')
@require_http_methods(['POST'])
def generate_survey_summary_view(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)
    if request.user.userprofile.role != 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    snapshot, snapshot_hash = survey_snapshot(survey)
    try:
        text = generate_survey_summary(snapshot)
    except SummaryError as exc:
        messages.error(request, str(exc))
    else:
        SurveySummary.objects.update_or_create(
            survey=survey,
            defaults={
                'text': text,
                'snapshot_hash': snapshot_hash,
                'completed_responses': snapshot['completed_responses'],
            },
        )
        messages.success(request, 'Survey summary generated.')
    return redirect(f"{reverse('survey_results', args=[survey.id])}?tab=sentiment")


@login_required(login_url='login')
def ai_generator_view(request):
    """AI Survey Generator"""
    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    if request.method == 'POST':
        topic = (request.POST.get('topic') or '').strip()
        if not topic:
            messages.error(request, 'Please enter a survey topic.')
            return redirect('ai_generator')

        def _parse_count(field_name, checkbox_name, default_val):
            if checkbox_name not in request.POST:
                return 0
            try:
                val = int(request.POST.get(field_name, default_val))
                return max(0, min(20, val))
            except (TypeError, ValueError):
                return default_val

        rating_count = _parse_count('rating_count', 'include_rating', 5)
        multiple_choice_count = _parse_count('multiple_choice_count', 'include_multiple_choice', 3)
        text_count = _parse_count('text_count', 'include_text', 2)

        if rating_count + multiple_choice_count + text_count == 0:
            messages.error(request, 'Please select at least one question category with 1 or more questions.')
            return redirect('ai_generator')

        # Generate questions using EGM
        generated_questions = generate_survey_questions(
            topic,
            rating_count=rating_count,
            multiple_choice_count=multiple_choice_count,
            text_count=text_count,
        )

        context = {
            'topic': topic,
            'generated_questions': generated_questions,
        }
        return render(request, 'admin/ai_generator_result.html', context)

    return render(request, 'admin/ai_generator.html')


@login_required(login_url='login')
def save_ai_survey_view(request):
    """Save AI-generated survey"""
    profile = request.user.userprofile
    if profile.role != 'admin':
        return JsonResponse({'error': 'Permission denied'}, status=403)

    if request.method == 'POST':
        data = json.loads(request.body)
        title = data.get('title')
        description = data.get('description')
        questions_data = data.get('questions', [])

        if not title or not questions_data:
            return JsonResponse({'error': 'Missing required fields'}, status=400)

        # Create survey
        survey = Survey.objects.create(
            title=title,
            description=description,
            created_by=request.user,
            status='draft'
        )

        # Create questions
        for idx, q_data in enumerate(questions_data, 1):
            max_options = q_data.get('max_options', 3)
            question = Question.objects.create(
                survey=survey,
                question_text=q_data['question_text'],
                question_type=q_data['question_type'],
                order=idx,
                max_options=max_options
            )

            # Add options for multiple choice (limit to max_options)
            if q_data['question_type'] == 'multiple_choice':
                options_list = q_data.get('options', [])[:max_options]
                for opt_idx, opt_text in enumerate(options_list, 1):
                    QuestionOption.objects.create(
                        question=question,
                        option_text=opt_text,
                        order=opt_idx
                    )

        logger.info(f"AI Survey created: {survey.id} by {request.user.email}")
        return JsonResponse({'success': True, 'survey_id': survey.id})

    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required(login_url='login')
def run_sentiment_analysis_view(request, survey_id):
    """Run sentiment analysis on survey responses"""
    survey = get_object_or_404(Survey, id=survey_id, created_by=request.user)

    profile = request.user.userprofile
    if profile.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')

    # Analyze open-ended responses
    text_answers = ResponseAnswer.objects.filter(
        question__survey=survey,
        question__question_type='text',
        response__is_complete=True
    )

    analyzed_count = 0
    for answer in text_answers:
        if answer.answer_text:
            # Only analyze if sentiment doesn't already exist
            if not SentimentAnalysis.objects.filter(response=answer.response).exists():
                sentiment_data = analyze_sentiment(answer.answer_text)
                SentimentAnalysis.objects.create(
                    response=answer.response,
                    **sentiment_data
                )
                analyzed_count += 1

    messages.success(request, f'Sentiment analysis completed. {analyzed_count} responses analyzed.')
    logger.info(f"Sentiment analysis run on survey: {survey.id}, {analyzed_count} responses analyzed")
    return redirect('survey_results', survey_id=survey.id)


# USER PORTAL

def _get_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _get_response_for_request(request, survey):
    if request.user.is_authenticated:
        return Response.objects.filter(survey=survey, user=request.user).first()
    session_key = _get_session_key(request)
    return Response.objects.filter(survey=survey, session_key=session_key).first()


def _get_or_create_response_for_request(request, survey):
    if request.user.is_authenticated:
        return Response.objects.get_or_create(survey=survey, user=request.user)
    session_key = _get_session_key(request)
    return Response.objects.get_or_create(
        survey=survey,
        session_key=session_key,
        defaults={'user': None},
    )


def user_surveys_view(request):
    """List available surveys for users without requiring login"""
    active_surveys = Survey.objects.filter(status='active')
    if request.user.is_authenticated:
        user_responses = Response.objects.filter(user=request.user, is_complete=True).values_list('survey_id', flat=True)
    else:
        session_key = _get_session_key(request)
        user_responses = Response.objects.filter(session_key=session_key, is_complete=True).values_list('survey_id', flat=True)

    context = {
        'active_surveys': active_surveys,
        'user_responses': user_responses,
    }
    return render(request, 'user/surveys_list.html', context)


def survey_landing_view(request, survey_id):
    """Public survey landing page"""
    survey = get_object_or_404(Survey, id=survey_id, status='active')
    return redirect('survey_introduction', survey_id=survey.id)


def survey_introduction_view(request, survey_id):
    """Survey introduction page"""
    survey = get_object_or_404(Survey, id=survey_id, status='active')

    # Check if visitor already has a response
    response = _get_response_for_request(request, survey)

    context = {
        'survey': survey,
        'response': response,
    }
    return render(request, 'user/introduction.html', context)


def restart_survey_view(request, survey_id):
    """Restart survey - delete previous draft and start fresh"""
    survey = get_object_or_404(Survey, id=survey_id, status='active')
    
    # Delete existing incomplete response and all its answers
    response = _get_response_for_request(request, survey)
    if response and not response.is_complete:
        response.delete()
    
    messages.info(request, 'Survey reset. You can now start fresh!')
    return redirect('take_survey', survey_id=survey.id)


def take_survey_view(request, survey_id, question_num=1):
    """Take survey - display one question at a time"""
    survey = get_object_or_404(Survey, id=survey_id, status='active')
    questions = survey.questions.all()
    total_questions = questions.count()

    if question_num < 1 or question_num > total_questions:
        return redirect('survey_introduction', survey_id=survey.id)

    question = questions[question_num - 1]

    # Get or create response
    response, created = _get_or_create_response_for_request(request, survey)

    if request.method == 'POST':
        form = ResponseAnswerForm(question, request.POST)
        if form.is_valid():
            answer_value = form.cleaned_data['answer']

            # Save answer
            answer_obj, _ = ResponseAnswer.objects.get_or_create(
                response=response,
                question=question
            )

            if question.question_type == 'multiple_choice':
                answer_obj.answer_option_id = answer_value
            elif question.question_type == 'rating':
                answer_obj.answer_rating = int(answer_value)
            else:  # text
                answer_obj.answer_text = answer_value

            answer_obj.save()

            # Move to next question
            if question_num < total_questions:
                return redirect('take_survey_question', survey_id=survey.id, question_num=question_num + 1)
            else:
                return redirect('survey_review', survey_id=survey.id)

    else:
        # Load existing answer if exists
        try:
            answer_obj = ResponseAnswer.objects.get(response=response, question=question)
            if question.question_type == 'multiple_choice' and answer_obj.answer_option:
                initial_data = {'answer': answer_obj.answer_option_id}
            elif question.question_type == 'rating' and answer_obj.answer_rating:
                initial_data = {'answer': answer_obj.answer_rating}
            elif question.question_type == 'text' and answer_obj.answer_text:
                initial_data = {'answer': answer_obj.answer_text}
            else:
                initial_data = {}
            form = ResponseAnswerForm(question, initial=initial_data)
        except ResponseAnswer.DoesNotExist:
            form = ResponseAnswerForm(question)

    context = {
        'survey': survey,
        'question': question,
        'question_num': question_num,
        'total_questions': total_questions,
        'progress_percentage': (question_num / total_questions) * 100,
        'form': form,
    }
    return render(request, 'user/survey.html', context)


def survey_review_view(request, survey_id):
    """Review survey answers before submission"""
    survey = get_object_or_404(Survey, id=survey_id, status='active')
    response = _get_response_for_request(request, survey)
    if response is None:
        return redirect('survey_introduction', survey_id=survey.id)

    answers = response.answers.select_related('question').all()

    if request.method == 'POST':
        response.is_complete = True
        response.save()
        messages.success(request, 'Survey submitted successfully!')
        respondent = request.user.email if request.user.is_authenticated else f"anonymous:{response.session_key}"
        logger.info(f"Survey submitted by {respondent}: {survey.id}")
        return redirect('survey_thankyou', survey_id=survey.id)

    context = {
        'survey': survey,
        'response': response,
        'answers': answers,
    }
    return render(request, 'user/review.html', context)


def survey_thankyou_view(request, survey_id):
    """Thank you page after survey completion"""
    survey = get_object_or_404(Survey, id=survey_id)
    return render(request, 'user/thankyou.html', {'survey': survey})
