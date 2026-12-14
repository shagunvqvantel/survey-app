from django import forms
from .models import Survey, Question, QuestionOption, ResponseAnswer, Response

class SurveyForm(forms.ModelForm):
    class Meta:
        model = Survey
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Survey Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Survey Description',
                'rows': 4
            })
        }


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'question_type', 'is_required', 'max_options']
        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your question',
                'rows': 3
            }),
            'question_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'is_required': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'max_options': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '10',
                'value': '3'
            })
        }


class QuestionOptionForm(forms.ModelForm):
    class Meta:
        model = QuestionOption
        fields = ['option_text']
        widgets = {
            'option_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Option text'
            })
        }


class ResponseAnswerForm(forms.Form):
    def __init__(self, question, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.question = question

        if question.question_type == 'multiple_choice':
            choices = [(opt.id, opt.option_text) for opt in question.options.all()]
            self.fields['answer'] = forms.ChoiceField(
                choices=[('', '-- Select an option --')] + choices,
                widget=forms.Select(attrs={'class': 'form-control'}),
                required=question.is_required
            )
        elif question.question_type == 'rating':
            self.fields['answer'] = forms.ChoiceField(
                choices=[('', '-- Select a rating --'),
                         (1, '1 - Poor'), (2, '2 - Fair'),
                         (3, '3 - Good'), (4, '4 - Very Good'), (5, '5 - Excellent')],
                widget=forms.Select(attrs={'class': 'form-control'}),
                required=question.is_required
            )
        else:  # text
            self.fields['answer'] = forms.CharField(
                widget=forms.Textarea(attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter your response',
                    'rows': 4
                }),
                required=question.is_required
            )
