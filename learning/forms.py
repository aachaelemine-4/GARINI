from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Settings, Task, User


class AccountForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name","username")


class TaskForm(forms.ModelForm):
    support = forms.FileField(label="Support PDF, photo ou audio (8 Mo maximum)",required=False)
    class Meta:
        model = Task
        fields = ("child","title","description","lesson_text","due_at","completion_mode")
        labels = {"child":"Enfant"}
        widgets = {"due_at":forms.DateTimeInput(attrs={"type":"datetime-local"},format="%Y-%m-%dT%H:%M")}
    def __init__(self,parent,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields["child"].queryset = parent.children.all()
    def clean_support(self):
        upload = self.cleaned_data["support"]
        if upload:
            validate_upload(upload)
        return upload


class PreferencesForm(forms.ModelForm):
    class Meta:
        model = Settings
        exclude = ("child",)


def validate_upload(upload,audio_only=False):
    if upload.size > 8*1024*1024:
        raise forms.ValidationError("La taille maximale est de 8 Mo.")
    prefix = upload.read(64)
    upload.seek(0)
    formats = [
        (prefix.startswith(b"%PDF-"),"application/pdf",".pdf"),
        (prefix.startswith(b"\xff\xd8\xff"),"image/jpeg",(".jpg",".jpeg")),
        (prefix.startswith(b"\x89PNG\r\n\x1a\n"),"image/png",".png"),
        (prefix.startswith(b"OggS"),"audio/ogg",(".ogg",".oga")),
        (prefix.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in prefix,"audio/webm",".webm"),
        (prefix.startswith(b"RIFF") and prefix[8:12]==b"WAVE","audio/wav",".wav"),
        (prefix.startswith(b"ID3"),"audio/mpeg",".mp3"),
    ]
    for matched,mime,extensions in formats:
        if matched and upload.name.lower().endswith(extensions) and (not audio_only or mime.startswith("audio/")):
            return mime
    raise forms.ValidationError("Le format du fichier est incompatible.")

class ChildProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name",)
        labels = {"first_name":"Prénom ou surnom"}
