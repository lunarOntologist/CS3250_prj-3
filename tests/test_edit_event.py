# tests for US5: owner edits their event
# author: Yasir Farah

from datetime import datetime

from app import db
from app.models import Event

NEW_INFO = {
    'title': 'Finals Study Night',
    'description': 'Moved to a bigger room',
    'location': 'Student Union',
    'start_time': '2030-01-11T17:00',
    'end_time': '2030-01-11T21:00',
    'capacity': 25,
}


def test_owner_can_edit_event(client, make_user, login, make_event):
    owner = make_user('owner@test.com')
    event = make_event(owner)
    login('owner@test.com')

    resp = client.post(f'/events/{event.eventId}/edit', data=NEW_INFO)
    assert resp.status_code == 302

    saved = db.session.get(Event, event.eventId)
    assert saved.title == 'Finals Study Night'
    assert saved.location == 'Student Union'
    assert saved.startTime == datetime(2030, 1, 11, 17, 0)
    assert saved.capacity == 25


def test_edit_page_shows_current_info(client, make_user, login, make_event):
    owner = make_user('owner@test.com')
    event = make_event(owner)
    login('owner@test.com')

    resp = client.get(f'/events/{event.eventId}/edit')
    page = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert 'Study Night' in page
    assert 'Library' in page


def test_other_user_cannot_edit(client, make_user, login, make_event):
    owner = make_user('owner@test.com')
    make_user('other@test.com')
    event = make_event(owner)
    login('other@test.com')

    resp = client.post(f'/events/{event.eventId}/edit', data=NEW_INFO)
    assert resp.status_code == 302

    saved = db.session.get(Event, event.eventId)
    assert saved.title == 'Study Night'


def test_end_before_start_is_rejected(client, make_user, login, make_event):
    owner = make_user('owner@test.com')
    event = make_event(owner)
    login('owner@test.com')

    bad = dict(NEW_INFO, end_time='2030-01-11T16:00')
    resp = client.post(f'/events/{event.eventId}/edit', data=bad)
    assert resp.status_code == 200
    assert 'End time must be after start time.' in resp.get_data(as_text=True)

    saved = db.session.get(Event, event.eventId)
    assert saved.title == 'Study Night'


def test_must_be_logged_in(client, make_user, make_event):
    owner = make_user('owner@test.com')
    event = make_event(owner)

    resp = client.get(f'/events/{event.eventId}/edit')
    assert resp.status_code == 302
    assert '/login' in resp.headers['Location']


def test_edit_counts_rsvp_spots(client, make_user, login, make_event, make_rsvp):
    owner = make_user('owner@test.com')
    event = make_event(owner)
    make_rsvp(event, make_user('a@test.com'))
    make_rsvp(event, make_user('b@test.com'), status='maybe')
    event.capacity = 8  # rsvp route took 2 spots
    db.session.commit()
    login('owner@test.com')

    page = client.get(f'/events/{event.eventId}/edit').get_data(as_text=True)
    assert 'value="10"' in page

    resp = client.post(f'/events/{event.eventId}/edit', data={**NEW_INFO, 'capacity': 1})
    assert 'capacity cannot be lower' in resp.get_data(as_text=True)
    assert db.session.get(Event, event.eventId).capacity == 8

    client.post(f'/events/{event.eventId}/edit', data=NEW_INFO)
    assert db.session.get(Event, event.eventId).capacity == 23
