from datetime import timedelta
from functools import wraps
from pathlib import Path
from uuid import uuid4

from django import forms
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AccountForm, PreferencesForm, TaskForm, validate_upload
from .limits import actor_id, login_name, remote_address, throttle
from .models import Asset, Attempt, Notice, Reward, Settings, Task
from .services import change_status


def gated(role):
    def decorate(view):
        @login_required
        @wraps(view)
        def protected(request,*args,**kwargs):
            if request.user.role != role:
                raise PermissionDenied
            return view(request,*args,**kwargs)
        return protected
    return decorate


def home(request):
    return render(request,"home.html")


@throttle("login-ip",120,60,remote_address)
@throttle("login-name",10,120,login_name)
def signin(request,role):
    form = AuthenticationForm(request,data=request.POST if request.method=="POST" else None)
    if request.method=="POST" and form.is_valid():
        user = form.get_user()
        if user.role == role:
            login(request,user)
            return redirect("dashboard")
        form.add_error(None,"Identifiant ou mot de passe incorrect.")
    return render(request,"login.html",{"form":form,"role":role})


@require_POST
def signout(request):
    logout(request)
    return redirect("home")


@throttle("account-ip",30,300,remote_address)
def account(request,child=False):
    if child and (not request.user.is_authenticated or request.user.role!="PARENT"):
        raise PermissionDenied
    form = AccountForm(request.POST if request.method=="POST" else None)
    if child:
        form.instance.role="CHILD"
        form.instance.parent=request.user
    if request.method=="POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            if child:
                Settings.objects.create(child=user)
        if not child:
            login(request,user,backend="django.contrib.auth.backends.ModelBackend")
        return redirect("dashboard")
    return render(request,"form.html",{"form":form,"title":"Ajouter un enfant" if child else "Créer mon compte parent"})


def scope(user):
    return Task.objects.filter(**({"created_by":user} if user.role=="PARENT" else {"child":user}),archived_at=None).select_related("child")


@login_required
def dashboard(request):
    user=request.user
    tasks=scope(user)
    if user.role=="PARENT" and request.GET.get("child","").isdecimal():
        tasks=tasks.filter(child=get_object_or_404(user.children,pk=request.GET["child"]))
    now=timezone.now()
    context={"children":user.children.all(),"done_count":tasks.filter(status="COMPLETED").count(),"late_count":tasks.filter(due_at__lt=now).exclude(status="COMPLETED").count(),"todo_count":tasks.exclude(status="COMPLETED").count(),"notices":user.notices.order_by("-created_at")[:20],"rewards":Reward.objects.filter(child=user,started_at=None,expires_at__gt=now)}
    context["recent_attempts"] = Attempt.objects.filter(task__in=tasks).select_related("task","task__child").order_by("-created_at")[:5]
    if request.GET.get("q"):
        tasks=tasks.filter(title__icontains=request.GET["q"][:140])
    if request.GET.get("status"):
        tasks=tasks.filter(status=request.GET["status"])
    from django.core.paginator import Paginator
    context["tasks"]=Paginator(tasks.order_by("-created_at"),20).get_page(request.GET.get("page"))
    return render(request,"dashboard.html",context)


@gated("PARENT")
def preferences(request,pk):
    child=get_object_or_404(request.user.children,pk=pk)
    prefs,_=Settings.objects.get_or_create(child=child)
    form=PreferencesForm(request.POST if request.method=="POST" else None,instance=prefs)
    if request.method=="POST" and form.is_valid():
        form.save()
        return redirect("dashboard")
    return render(request,"form.html",{"title":"Préférences de "+child.username,"form":form})


@gated("PARENT")
def reset_child(request,pk):
    child=get_object_or_404(request.user.children,pk=pk)
    form=SetPasswordForm(child,request.POST if request.method=="POST" else None)
    if request.method=="POST" and form.is_valid():
        form.save()
        return redirect("dashboard")
    return render(request,"form.html",{"title":"Changer le mot de passe de "+child.username,"form":form})


def private_name(upload):
    return "learning/"+uuid4().hex+Path(upload.name).suffix.lower()


@gated("PARENT")
@throttle("task-upload",40,300,actor_id)
def edit_task(request,pk=None):
    instance=get_object_or_404(scope(request.user),pk=pk) if pk else None
    form=TaskForm(request.user, request.POST if request.method=="POST" else None,request.FILES,instance=instance)
    if request.method=="POST" and form.is_valid():
        try:
            with transaction.atomic():
                task=form.save(commit=False)
                task.created_by=request.user
                if instance and Task.objects.filter(pk=pk).exclude(child=task.child).exists():
                    raise PermissionDenied
                task.save()
                upload=form.cleaned_data["support"]
                if upload:
                    asset=Asset(task=task,filename=Path(upload.name).name[:150],mime_type=validate_upload(upload))
                    asset.file.save(private_name(upload),upload)
            return redirect("task",pk=task.pk)
        except (OSError,RuntimeError):
            form.add_error(None,"Le stockage privé est indisponible. Réessaie plus tard.")
    return render(request,"form.html",{"form":form,"title":"Modifier la mission" if pk else "Créer une mission"})


@login_required
def detail(request,pk):
    from django.core.paginator import Paginator
    task = get_object_or_404(scope(request.user),pk=pk)
    attempts = Paginator(task.attempts.order_by("-number"),10).get_page(request.GET.get("attempt_page"))
    return render(request,"task.html",{"task":task,"attempts":attempts})


@login_required
@require_POST
def transition(request,pk):
    try:
        change_status(request.user,pk,request.POST.get("action"))
    except Task.DoesNotExist:
        raise Http404
    return redirect("task",pk=pk)


@gated("PARENT")
@require_POST
def archive(request,pk):
    task=get_object_or_404(scope(request.user),pk=pk)
    task.archived_at=timezone.now()
    task.save(update_fields=["archived_at"])
    return redirect("dashboard")


@gated("CHILD")
@require_POST
@throttle("audio-upload",20,300,actor_id)
def record(request,pk):
    task=get_object_or_404(scope(request.user),pk=pk)
    upload=request.FILES.get("audio")
    try:
        if not upload:
            raise forms.ValidationError("Sélectionne un enregistrement.")
        mime=validate_upload(upload,True)
        with transaction.atomic():
            task=get_object_or_404(scope(request.user).select_for_update(),pk=pk)
            number=(task.attempts.aggregate(n=Max("number"))["n"] or 0)+1
            row=Attempt(task=task,number=number,reference_text_snapshot=task.lesson_text,mime_type=mime)
            row.file.save(private_name(upload),upload)
        messages.success(request,"Récitation enregistrée. L’analyse automatique est indisponible.")
    except forms.ValidationError as exc:
        messages.error(request,exc.messages[0])
    except (OSError,RuntimeError):
        messages.error(request,"Le stockage privé est indisponible.")
    return redirect("task",pk=pk)


@login_required
def download(request,pk,attempt=False):
    obj=get_object_or_404(Attempt if attempt else Asset,pk=pk,task__in=scope(request.user))
    response=FileResponse(obj.file.open("rb"),content_type=obj.mime_type,as_attachment=obj.mime_type=="application/pdf",filename=Path(obj.file.name).name if attempt else obj.filename)
    response["Cache-Control"]="private, no-store"
    return response


@gated("CHILD")
@require_POST
@transaction.atomic
def play(request,pk):
    now=timezone.now()
    reward=get_object_or_404(Reward.objects.select_for_update(),pk=pk,child=request.user,started_at=None,expires_at__gt=now)
    reward.started_at=now
    reward.save(update_fields=["started_at"])
    return redirect("game",pk=pk)


@gated("CHILD")
def game(request,pk):
    now=timezone.now()
    reward=get_object_or_404(Reward,pk=pk,child=request.user,started_at__isnull=False)
    end=min(reward.expires_at,reward.started_at+timedelta(seconds=reward.duration_seconds))
    if end<=now:
        return redirect("dashboard")
    return render(request,"game.html",{"expires_at":int(end.timestamp()*1000)})

@gated("CHILD")
@require_POST
@transaction.atomic
def activity(request,pk):
    from .models import PageActivity, User
    task=get_object_or_404(scope(request.user),pk=pk,status="IN_PROGRESS")
    signal=request.POST.get("signal")
    if signal not in ("hidden","visible"):
        return JsonResponse({"error":"Signal inconnu"},status=400)
    User.objects.select_for_update().get(pk=request.user.pk)
    state,_=PageActivity.objects.get_or_create(child=request.user,defaults={"task":task})
    prefs,_=Settings.objects.get_or_create(child=request.user)
    now=timezone.now()
    if signal=="hidden":
        if state.task_id!=pk or not state.hidden_at:
            state.task=task
            state.hidden_at=now
            state.save(update_fields=["task","hidden_at"])
    elif state.task_id==pk and state.hidden_at:
        duration=(now-state.hidden_at).total_seconds()
        if duration>=prefs.exit_threshold_seconds and prefs.notifications_enabled and prefs.notify_exit:
            Notice.objects.get_or_create(event_key=f"visibility:{state.child_id}:{state.hidden_at.isoformat()}",defaults={"parent":task.created_by,"child":request.user,"message":f"La page « {task.title} » a été masquée. Signal indicatif du navigateur."})
        state.hidden_at=None
        state.save(update_fields=["hidden_at"])
    return JsonResponse({"ok":True})

@gated("PARENT")
def edit_child(request,pk):
    from .forms import ChildProfileForm
    child=get_object_or_404(request.user.children,pk=pk)
    form=ChildProfileForm(request.POST if request.method=="POST" else None,instance=child)
    if request.method=="POST" and form.is_valid():
        form.save()
        return redirect("dashboard")
    return render(request,"form.html",{"title":"Modifier le profil de "+child.username,"form":form})
