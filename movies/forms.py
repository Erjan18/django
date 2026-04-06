from django import forms
from .models import Comment,Rating

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Напишите комментарий...'}),
        }




from django import forms
from .models import Rating

from django import forms
from .models import Rating

class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ['value']
        widgets = {
            'value': forms.RadioSelect(
                attrs={'class': 'form-check-input'}
            )
        }
        labels = {
            'value': 'Оцените фильм:',
        }

