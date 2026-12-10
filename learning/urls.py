from django.urls import path
from . import views as v

urlpatterns=[
    path("",v.home,name="home"),
    path("parent/connexion/",v.signin,{"role":"PARENT"},name="parent_login"),
    path("enfant/connexion/",v.signin,{"role":"CHILD"},name="child_login"),
    path("inscription/",v.account,name="signup"),
    path("deconnexion/",v.signout,name="logout"),
    path("espace/",v.dashboard,name="dashboard"),
    path("enfants/ajouter/",v.account,{"child":True},name="child_new"),
    path("enfants/<int:pk>/preferences/",v.preferences,name="settings"),
    path("enfants/<int:pk>/mot-de-passe/",v.reset_child,name="reset_child"),
    path("missions/ajouter/",v.edit_task,name="task_new"),
    path("missions/<int:pk>/",v.detail,name="task"),
    path("missions/<int:pk>/modifier/",v.edit_task,name="task_edit"),
    path("missions/<int:pk>/archiver/",v.archive,name="archive"),
    path("missions/<int:pk>/transition/",v.transition,name="transition"),
    path("missions/<int:pk>/reciter/",v.record,name="record"),
    path("supports/<int:pk>/",v.download,name="asset"),
    path("recitations/<int:pk>/audio/",v.download,{"attempt":True},name="audio"),
    path("recompenses/<int:pk>/jouer/",v.play,name="play"),
    path("jeu/<int:pk>/",v.game,name="game"),
]

urlpatterns.append(path("missions/<int:pk>/activite/",v.activity,name="activity"))

urlpatterns.append(path("enfants/<int:pk>/modifier/",v.edit_child,name="child_edit"))
