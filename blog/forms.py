from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('name', 'body')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '你的昵称'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '写下你的评论...'}),
        }
