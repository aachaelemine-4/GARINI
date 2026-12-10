from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q


class User(AbstractUser):
    role = models.CharField(max_length=6, choices=[("PARENT","Parent"),("CHILD","Enfant")], default="PARENT")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(role="PARENT", parent=None) | Q(role="CHILD", parent__isnull=False), name="valid_family_role")]


class Settings(models.Model):
    child = models.OneToOneField(User, on_delete=models.PROTECT)
    game_tasks_required = models.PositiveSmallIntegerField("Tâches par récompense", default=3, validators=[MinValueValidator(1),MaxValueValidator(30)])
    game_duration_minutes = models.PositiveSmallIntegerField("Minutes de jeu", default=5, validators=[MinValueValidator(1),MaxValueValidator(30)])
    exit_threshold_seconds = models.PositiveSmallIntegerField("Seuil de sortie (secondes)",default=30, validators=[MinValueValidator(5),MaxValueValidator(600)])
    notifications_enabled = models.BooleanField("Notifications activées",default=True)
    notify_exit = models.BooleanField("Signaler les sorties de page",default=True)
    notify_task_completed = models.BooleanField("Signaler les tâches soumises ou terminées",default=True)


class Reward(models.Model):
    child = models.ForeignKey(User,on_delete=models.PROTECT)
    duration_seconds = models.PositiveIntegerField()
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    started_at = models.DateTimeField(null=True)


class Task(models.Model):
    child = models.ForeignKey(User,on_delete=models.PROTECT,related_name="tasks")
    created_by = models.ForeignKey(User,on_delete=models.PROTECT,related_name="assigned")
    title = models.CharField("Titre",max_length=140)
    description = models.TextField("Consignes",max_length=5000)
    lesson_text = models.TextField("Texte de récitation",blank=True,max_length=12000)
    due_at = models.DateTimeField("Échéance",null=True,blank=True)
    completion_mode = models.CharField("Validation",max_length=8,choices=[("MANUAL","Par l’enfant"),("PARENT","Par le parent")], default="PARENT")
    status = models.CharField(max_length=20,choices=[("TODO","À faire"),("IN_PROGRESS","En cours"),("WAITING_PARENT","À valider"),("COMPLETED","Terminée")],default="TODO")
    reward = models.ForeignKey(Reward,on_delete=models.PROTECT,null=True,related_name="tasks")
    completed_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    archived_at = models.DateTimeField(null=True)
    class Meta:
        indexes = [models.Index(fields=["child","status"]),models.Index(fields=["child","due_at"])]


class Notice(models.Model):
    parent = models.ForeignKey(User,on_delete=models.PROTECT,related_name="notices")
    child = models.ForeignKey(User,on_delete=models.PROTECT,related_name="+")
    event_key = models.CharField(max_length=128,unique=True)
    message = models.CharField(max_length=240)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.message

class Asset(models.Model):
    task = models.ForeignKey(Task,on_delete=models.PROTECT,related_name="assets")
    file = models.FileField()
    filename = models.CharField(max_length=150)
    mime_type = models.CharField(max_length=100)


class Attempt(models.Model):
    task = models.ForeignKey(Task,on_delete=models.PROTECT,related_name="attempts")
    number = models.PositiveIntegerField()
    file = models.FileField()
    mime_type = models.CharField(max_length=100)
    reference_text_snapshot = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=16,default="UNANALYSED")
    class Meta:
        constraints = [models.UniqueConstraint(fields=["task","number"],name="unique_attempt_number")]

class PageActivity(models.Model):
    child = models.OneToOneField(User,on_delete=models.PROTECT)
    task = models.ForeignKey(Task,on_delete=models.PROTECT)
    hidden_at = models.DateTimeField(null=True)
