from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from .models import Notice, Reward, Settings, Task, User


@transaction.atomic
def change_status(actor, task_id, action):
    scope = {"created_by": actor} if actor.role == "PARENT" else {"child": actor}
    task = Task.objects.select_for_update().get(pk=task_id, archived_at=None, **scope)
    User.objects.select_for_update().get(pk=task.child_id)
    prefs, _ = Settings.objects.get_or_create(child_id=task.child_id)
    if actor.role == "CHILD" and action == "start" and task.status == "TODO":
        task.status = "IN_PROGRESS"
    elif actor.role == "CHILD" and action == "submit" and task.status == "IN_PROGRESS":
        task.status = "WAITING_PARENT" if task.completion_mode == "PARENT" else "COMPLETED"
    elif actor.role == "PARENT" and action == "approve" and task.status == "WAITING_PARENT":
        task.status = "COMPLETED"
    else:
        raise PermissionDenied
    now = timezone.now()
    if task.status == "COMPLETED":
        task.completed_at = now
    task.save(update_fields=["status","completed_at"])
    if task.status in ("COMPLETED","WAITING_PARENT") and prefs.notifications_enabled and prefs.notify_task_completed:
        Notice.objects.get_or_create(event_key=f"task:{task.pk}:{task.status}", defaults={"parent":task.created_by,"child":task.child,"message":f"{task.title} · {task.get_status_display()}"})
    if task.status == "COMPLETED":
        eligible = list(Task.objects.filter(child_id=task.child_id,status="COMPLETED",reward=None).order_by("completed_at","pk").values_list("pk",flat=True)[:prefs.game_tasks_required])
        if len(eligible) == prefs.game_tasks_required:
            reward = Reward.objects.create(child_id=task.child_id,duration_seconds=prefs.game_duration_minutes*60,expires_at=now+timedelta(days=7))
            Task.objects.filter(pk__in=eligible).update(reward=reward)
    return task
