from django import forms
from .models import Message, Comment

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['nickname', 'content']
        widgets = {
            'nickname': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '你的昵称'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '写下你想说的话...'}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['nickname', 'content']
        widgets = {
            'nickname': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '你的昵称'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': '回复这条留言...'}),
        }

