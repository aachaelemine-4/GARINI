from datetime import timedelta
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Notice, Reward, Settings, Task, User
from .services import change_status


class FamilyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.parent=User.objects.create_user("parent")
        cls.other=User.objects.create_user("other")
        cls.child=User.objects.create_user("child",role="CHILD",parent=cls.parent)
        cls.task=Task.objects.create(created_by=cls.parent,child=cls.child,title="Lecture")
        Settings.objects.create(child=cls.child,game_tasks_required=1)

    def test_other_parent_cannot_read_task(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("task",args=[self.task.pk])).status_code,404)
        self.assertEqual(self.client.get(reverse("settings",args=[self.child.pk])).status_code,404)

    def test_other_parent_cannot_assign(self):
        self.client.force_login(self.other)
        self.client.post(reverse("task_new"),{"child":self.child.pk,"title":"x","description":"y","completion_mode":"MANUAL"})
        self.assertEqual(Task.objects.count(),1)

    def test_child_cannot_approve_or_choose_status(self):
        with self.assertRaises(PermissionDenied):
            change_status(self.child,self.task.pk,"approve")
        change_status(self.child,self.task.pk,"start")
        change_status(self.child,self.task.pk,"submit")
        self.task.refresh_from_db()
        self.assertEqual(self.task.status,"WAITING_PARENT")
        self.assertFalse(Reward.objects.exists())

    def test_reward_and_notices_are_single_use(self):
        change_status(self.child,self.task.pk,"start")
        change_status(self.child,self.task.pk,"submit")
        change_status(self.parent,self.task.pk,"approve")
        with self.assertRaises(PermissionDenied):
            change_status(self.parent,self.task.pk,"approve")
        self.assertEqual(Notice.objects.count(),2)
        reward=Reward.objects.get()
        self.client.force_login(self.child)
        self.assertEqual(self.client.post(reverse("play",args=[reward.pk])).status_code,302)
        self.assertEqual(self.client.post(reverse("play",args=[reward.pk])).status_code,404)

    def test_expired_reward_blocked(self):
        reward=Reward.objects.create(child=self.child,duration_seconds=60,expires_at=timezone.now()-timedelta(seconds=1))
        self.client.force_login(self.child)
        self.assertEqual(self.client.post(reverse("play",args=[reward.pk])).status_code,404)

    def test_child_account_is_bound_to_logged_in_parent(self):
        self.client.force_login(self.parent)
        self.client.post(reverse("child_new"),{"username":"second","password1":"Planet-9275-orbit","password2":"Planet-9275-orbit","role":"PARENT","parent":self.other.pk})
        child=User.objects.get(username="second")
        self.assertEqual((child.role,child.parent),("CHILD",self.parent))
        self.assertTrue(child.check_password("Planet-9275-orbit"))

    def test_recitation_rejects_disguised_file(self):
        self.client.force_login(self.child)
        response=self.client.post(reverse("record",args=[self.task.pk]),{"audio":SimpleUploadedFile("fake.webm",b"<script>")})
        self.assertEqual(response.status_code,302)
        self.assertFalse(self.task.attempts.exists())

    def test_visibility_requires_elapsed_time_and_deduplicates(self):
        from .models import PageActivity
        self.client.force_login(self.child)
        change_status(self.child,self.task.pk,"start")
        url=reverse("activity",args=[self.task.pk])
        self.client.post(url,{"signal":"hidden"})
        self.client.post(url,{"signal":"visible"})
        self.assertEqual(Notice.objects.count(),0)
        self.client.post(url,{"signal":"hidden"})
        PageActivity.objects.update(hidden_at=timezone.now()-timedelta(minutes=2))
        self.client.post(url,{"signal":"visible"})
        self.client.post(url,{"signal":"visible"})
        self.assertEqual(Notice.objects.count(),1)

    def test_limited_login_attempts(self):
        from django.core.cache import cache
        cache.clear()
        try:
            for _ in range(10):
                response=self.client.post(reverse("child_login"),{"username":"missing"})
            self.assertEqual(response.status_code,200)
            response=self.client.post(reverse("child_login"),{"username":"missing"})
            self.assertEqual(response.status_code,429)
        finally:
            cache.clear()

    def test_private_audio_round_trip(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as temp, self.settings(MEDIA_ROOT=temp):
            self.client.force_login(self.child)
            import io, wave
            recording=io.BytesIO()
            with wave.open(recording,"wb") as stream:
                stream.setparams((1,2,8000,0,"NONE","not compressed"))
                stream.writeframes(b"\x00\x00"*800)
            audio=recording.getvalue()
            self.client.post(reverse("record",args=[self.task.pk]),{"audio":SimpleUploadedFile("test.wav",audio,content_type="audio/wav")})
            attempt=self.task.attempts.get()
            url=reverse("audio",args=[attempt.pk])
            self.client.force_login(self.other)
            self.assertEqual(self.client.get(url).status_code,404)
            self.client.force_login(self.parent)
            response=self.client.get(url)
            self.assertEqual(b"".join(response.streaming_content),audio)
            self.assertEqual(response["Cache-Control"],"private, no-store")

    def test_sibling_and_parent_routes_are_isolated(self):
        sibling=User.objects.create_user("sibling",role="CHILD",parent=self.parent)
        self.client.force_login(sibling)
        self.assertEqual(self.client.get(reverse("task",args=[self.task.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse("transition",args=[self.task.pk]),{"action":"start"}).status_code,404)
        self.assertEqual(self.client.get(reverse("task_new")).status_code,403)
        self.assertEqual(self.client.get(reverse("child_new")).status_code,403)

    def test_forms_require_csrf(self):
        from django.test import Client
        browser=Client(enforce_csrf_checks=True)
        browser.force_login(self.child)
        url=reverse("transition",args=[self.task.pk])
        self.assertEqual(browser.post(url,{"action":"start"}).status_code,403)
        browser.get(reverse("task",args=[self.task.pk]))
        self.assertEqual(browser.post(url,{"action":"start","csrfmiddlewaretoken":browser.cookies["csrftoken"].value}).status_code,302)

    def test_local_parent_and_child_journey(self):
        from django.test import Client
        parent,child=Client(),Client()
        response=parent.post(reverse("signup"),{"username":"familydemo","password1":"Spring-9275-orbit","password2":"Spring-9275-orbit"},follow=True)
        self.assertContains(response,"familydemo")
        response=parent.post(reverse("child_new"),{"username":"familykid","password1":"River-9275-orbit","password2":"River-9275-orbit"},follow=True)
        self.assertContains(response,"familykid")
        kid=User.objects.get(username="familykid")
        response=parent.post(reverse("task_new"),{"child":kid.pk,"title":"Récite en arabe","description":"اقرأ","completion_mode":"PARENT"},follow=True)
        self.assertContains(response,"اقرأ")
        task=kid.tasks.get()
        response=child.post(reverse("child_login"),{"username":"familykid","password":"River-9275-orbit"},follow=True)
        self.assertContains(response,task.title)
        url=reverse("transition",args=[task.pk])
        self.assertEqual(child.post(url,{"action":"start"}).status_code,302)
        self.assertEqual(child.post(url,{"action":"submit"}).status_code,302)
        self.assertEqual(parent.post(url,{"action":"approve"}).status_code,302)
        self.assertContains(parent.get(reverse("dashboard")),"Terminée")
