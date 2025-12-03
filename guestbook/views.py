from django.shortcuts import render, redirect, get_object_or_404
from .models import Message
from .forms import MessageForm, CommentForm
from django.http import HttpResponseRedirect
from django.urls import reverse

def index(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('guestbook:index')
    else:
        form = MessageForm()
    
    messages = Message.objects.prefetch_related('comments').all()
    return render(request, 'guestbook/index.html', {
        'form': form,
        'messages': messages,
        'comment_form': CommentForm()
    })

def add_comment(request, pk):
    message = get_object_or_404(Message, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.message = message
            comment.save()
            return HttpResponseRedirect(reverse('guestbook:index') + f'#message-{pk}')
    return redirect('guestbook:index')

def message_detail(request, pk):
    message = get_object_or_404(Message, pk=pk)
    comments = message.comments.all()
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.message = message
            comment.save()
            return redirect('guestbook:message_detail', pk=pk)
    else:
        form = CommentForm()
        
    return render(request, 'guestbook/message_detail.html', {
        'message': message,
        'comments': comments,
        'form': form
    })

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


