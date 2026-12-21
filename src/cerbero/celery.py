import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cerbero.settings.dev")

app = Celery("cerbero")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@app.task(name="cerbero.ping")
def ping() -> str:
    return "pong"
