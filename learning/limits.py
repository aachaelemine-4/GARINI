from functools import wraps
from django.core.cache import cache
from django.http import HttpResponse
from django.utils.crypto import salted_hmac


def throttle(bucket, limit, seconds, identity):
    """Bound repeated posts per worker without persisting personal identifiers."""
    def decorate(view):
        @wraps(view)
        def checked(request,*args,**kwargs):
            if request.method == "POST":
                key=salted_hmac("garini:"+bucket,identity(request)).hexdigest()
                if cache.add(key,1,timeout=seconds):
                    count=1
                else:
                    try:
                        count=cache.incr(key)
                    except ValueError:
                        cache.add(key,1,timeout=seconds)
                        count=1
                if count>limit:
                    response=HttpResponse("Trop de tentatives. Réessaie dans quelques minutes.",status=429)
                    response["Retry-After"]=str(seconds)
                    return response
            return view(request,*args,**kwargs)
        return checked
    return decorate


def remote_address(request):
    return request.META.get("REMOTE_ADDR","inconnue")


def login_name(request):
    return request.POST.get("username","")[:150].strip().casefold()


def actor_id(request):
    return str(request.user.pk)
