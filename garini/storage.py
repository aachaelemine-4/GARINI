"""Access private Supabase Storage objects exclusively through authorized Django views."""
import os
from urllib.parse import quote
from uuid import uuid4

import requests
from django.core.files.base import ContentFile
from django.core.files.storage import Storage

class PrivateStorage(Storage):
    def _request(self, method, name, **kwargs):
        endpoint = os.environ["SUPABASE_URL"].rstrip("/")
        bucket = quote(os.environ["SUPABASE_STORAGE_BUCKET"], safe="")
        token = os.getenv("GARINI_STORAGE_TOKEN")
        if token:
            headers = {"Authorization": "Bearer " + os.environ["SUPABASE_ANON_KEY"],
                       "x-garini-storage-token": token}
            url = f"{endpoint}/functions/v1/garini-private-storage/{quote(name, safe='')}"
        else:
            key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
            headers = {"apikey": key, "Authorization": "Bearer " + key}
            url = f"{endpoint}/storage/v1/object/{bucket}/{quote(name, safe='')}"
        headers.update(kwargs.pop("headers", {}))
        response = requests.request(method, url,
                                    headers=headers, timeout=15, **kwargs)
        if not response.ok:
            raise OSError("Stockage privé indisponible.")
        return response

    def get_available_name(self, name, max_length=None):
        return uuid4().hex + "." + name.rsplit(".", 1)[-1][:8]

    def _save(self, name, content):
        self._request("POST", name, data=content,
                      headers={"Content-Type": getattr(content, "content_type", "application/octet-stream")})
        return name

    def _open(self, name, mode="rb"):
        return ContentFile(self._request("GET", name).content, name=name)

    def delete(self, name):
        self._request("DELETE", name)
