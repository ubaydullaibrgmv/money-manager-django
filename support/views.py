from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .models import Conversation, Message
from .forms import MessageForm
from django.db.models import Count, Q


@login_required
def support_chat(request):
    conversation, created = Conversation.objects.get_or_create(user=request.user)
    messages = conversation.messages.all().order_by("created_at")

    messages.filter(sender_type="admin", is_read=False).update(is_read=True)

    form = MessageForm()
    return render(request, "support/user_chat.html", {
        "conversation": conversation,
        "messages": messages,
        "form": form
    })


@login_required
def send_message_user(request):
    conversation, created = Conversation.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.conversation = conversation
            msg.sender_type = "user"
            msg.save()
            conversation.save()

    return redirect("support:support_chat")


@staff_member_required
def admin_conversations(request):
    conversations = Conversation.objects.annotate(
        unread_count=Count('messages', filter=Q(messages__sender_type='user', messages__is_read=False))
    ).order_by("-updated_at")

    return render(request, "support/admin_conversations.html", {
        "conversations": conversations
    })


@staff_member_required
def admin_chat_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id)
    messages_list = conversation.messages.all().order_by('created_at')

    conversation.messages.filter(sender_type='user', is_read=False).update(is_read=True)

    if request.method == "POST":
        text = request.POST.get("message")
        if text:
            Message.objects.create(
                conversation=conversation,
                sender_type='admin',
                text=text
            )
            return redirect('support:admin_chat_detail', conversation_id=conversation.id)

    return render(request, "support/admin_chat_detail.html", {
        "conversation": conversation,
        "chat_messages": messages_list
    })
@staff_member_required
def send_message_admin(request, pk):
    conversation = get_object_or_404(Conversation, pk=pk)

    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.conversation = conversation
            msg.sender_type = "admin"
            msg.save()
            conversation.save()

    return redirect("support:admin_chat_detail", conversation_id=conversation.pk)