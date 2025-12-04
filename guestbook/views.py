from django.shortcuts import render, redirect, get_object_or_404
from .models import Message
from .forms import MessageForm, CommentForm
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required

def index(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('users:login')
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.nickname = request.user.username
            message.save()
            return redirect('guestbook:index')
    else:
        form = MessageForm()
    
    messages = Message.objects.prefetch_related('comments').all()
    return render(request, 'guestbook/index.html', {
        'form': form,
        'messages': messages,
        'comment_form': CommentForm()
    })

@login_required
def add_comment(request, pk):
    message = get_object_or_404(Message, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.message = message
            comment.nickname = request.user.username
            comment.save()
            return HttpResponseRedirect(reverse('guestbook:index') + f'#message-{pk}')
    return redirect('guestbook:index')

def message_detail(request, pk):
    message = get_object_or_404(Message, pk=pk)
    comments = message.comments.all()
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('users:login')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.message = message
            comment.nickname = request.user.username
            comment.save()
            return redirect('guestbook:message_detail', pk=pk)
    else:
        form = CommentForm()
        
    return render(request, 'guestbook/message_detail.html', {
        'message': message,
        'comments': comments,
        'form': form
    })

@login_required
def like_message(request, pk):
    message = get_object_or_404(Message, pk=pk)
    # 使用 session 防止重复点赞
    session_key = f'liked_message_{pk}'
    if not request.session.get(session_key, False):
        message.likes_count += 1
        message.save()
        request.session[session_key] = True
    
    # 返回之前的页面
    next_url = request.META.get('HTTP_REFERER', reverse('guestbook:index'))
    return HttpResponseRedirect(next_url)


