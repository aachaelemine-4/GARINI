from datetime import timedelta
from secrets import token_urlsafe
from django.conf import settings
from django.core.management.base import BaseCommand,CommandError
from django.db import connection,transaction
from django.utils import timezone
from learning.models import Settings,Task,User


class Command(BaseCommand):
    help="Créer une famille fictive et trois missions pour une présentation locale."

    @transaction.atomic
    def handle(self,*args,**options):
        if not settings.DEBUG or connection.vendor!="sqlite":
            raise CommandError("Cette commande est réservée à la démonstration SQLite locale.")
        if User.objects.filter(username__in=["demo.parent","demo.enfant"]).exists():
            raise CommandError("Une famille de démonstration existe déjà. Ses données sont préservées.")
        parent_password=token_urlsafe(12)
        child_password=token_urlsafe(12)
        parent=User.objects.create_user("demo.parent",password=parent_password,first_name="Mariam")
        child=User.objects.create_user("demo.enfant",password=child_password,first_name="Sami",role="CHILD",parent=parent)
        Settings.objects.create(child=child,game_tasks_required=1,game_duration_minutes=3)
        missions=[
            ("Les nombres du jardin","Dans ton cahier, dessine quatre fleurs. Ajoute trois fleurs. Compte le bouquet.","","MANUAL"),
            ("Une petite graine","Lis ce texte doucement, puis enregistre ta récitation.","Une petite graine dort dans la terre. Après la pluie, une feuille verte apparaît.","PARENT"),
            ("صباح الخير","Lis la phrase en arabe à voix haute, puis demande une validation.","أشرقت الشمس في الصباح. ذهب سامي إلى المدرسة.","PARENT"),
        ]
        for n,(title,description,lesson,mode) in enumerate(missions,1):
            Task.objects.create(child=child,created_by=parent,title=title,description=description,lesson_text=lesson,completion_mode=mode,due_at=timezone.now()+timedelta(days=n))
        self.stdout.write(f"Parent local : demo.parent / {parent_password}\nEnfant local : demo.enfant / {child_password}")
