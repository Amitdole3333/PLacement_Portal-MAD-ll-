"""
celery_worker.py
----------------
Celery application factory for the Placement Portal.

How to start the worker (from project root):
    celery -A backend.celery_worker.celery worker --loglevel=info

How to start the beat scheduler (for periodic tasks):
    celery -A backend.celery_worker.celery beat --loglevel=info

For development without Redis, tasks run synchronously via task_always_eager.
"""

from celery import Celery
from celery.schedules import crontab


def make_celery(app):
    """Create and configure a Celery instance tied to the Flask app."""
    celery = Celery(
        app.import_name,
        broker=app.config.get('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
        backend=app.config.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
        include=[
            'backend.tasks.reminder',
            'backend.tasks.report',
            'backend.tasks.export',
        ]
    )

    # Apply config
    celery.conf.update(
        broker_url=app.config.get('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
        result_backend=app.config.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
        timezone='Asia/Kolkata'
    )

    # If Redis is not available, run tasks synchronously (dev fallback)
    try:
        import redis as redis_lib
        r = redis_lib.StrictRedis.from_url(app.config.get('REDIS_URL', 'redis://localhost:6379/0'))
        r.ping()
    except Exception:
        # Redis not reachable — run all tasks inline so the app still works
        celery.conf.update(task_always_eager=True, task_eager_propagates=True)

    # Periodic task schedule
    celery.conf.beat_schedule = {
        # Runs every day at 8:00 AM
        'daily-deadline-reminder': {
            'task': 'backend.tasks.reminder.send_deadline_reminders',
            'schedule': crontab(hour=8, minute=0),
        },
    }

    celery.conf.timezone = 'Asia/Kolkata'

    # Keep Flask app context available inside tasks
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


# This is used when running `celery -A backend.celery_worker.celery ...`
from backend.app import create_app as _create_app

flask_app = _create_app()
celery = make_celery(flask_app)
