import os
from celery import Celery

broker_url = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/1")

app = Celery("workers", broker=broker_url)

@app.task
def sample_task(x, y):
    return x + y
