# test setup: fresh in-memory database for every test
# author: Yasir Farah

import os
import sys
from datetime import datetime

import bcrypt
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'src'))

# set these before the app is imported
os.environ['SECRET_KEY'] = 'test-secret'
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

from app import app as flask_app, db  # noqa: E402
from app.models import User, Event, RSVP  # noqa: E402

PASSWORD = 'password123'


@pytest.fixture()
def app():
    flask_app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def make_user(app):
    def _make_user(email, name='Test User'):
        user = User(
            username=name,
            email=email,
            passwd=bcrypt.hashpw(PASSWORD.encode('utf-8'), bcrypt.gensalt())
        )
        db.session.add(user)
        db.session.commit()
        return user
    return _make_user


@pytest.fixture()
def login(client):
    def _login(email):
        return client.post('/login', data={'email': email, 'passwd': PASSWORD})
    return _login


@pytest.fixture()
def make_event(app):
    def _make_event(owner, title='Study Night'):
        event = Event(
            creatorId=owner.userId,
            title=title,
            description='Group study for finals',
            location='Library',
            startTime=datetime(2030, 1, 10, 18, 0),
            endTime=datetime(2030, 1, 10, 20, 0),
            capacity=10
        )
        db.session.add(event)
        db.session.commit()
        return event
    return _make_event


@pytest.fixture()
def make_rsvp(app):
    def _make_rsvp(event, user, status='going'):
        rsvp = RSVP(eventId=event.eventId, userId=user.userId, status=status)
        db.session.add(rsvp)
        db.session.commit()
        return rsvp
    return _make_rsvp
