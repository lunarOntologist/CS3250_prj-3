# tests for US6: people who rsvpd can suggest changes to the owner
# author: Yasir Farah

from datetime import datetime

from app.models import EditRequest

SUGGESTION = {
    'title': 'Study Night',
    'location': 'Student Union',
    'start_time': '2030-01-10T19:00',
    'end_time': '2030-01-10T21:00',
    'comment': 'Library closes early that day',
}


def test_rsvpd_user_can_suggest(client, make_user, login, make_event, make_rsvp):
    owner = make_user('owner@test.com')
    guest = make_user('guest@test.com')
    event = make_event(owner)
    make_rsvp(event, guest, 'going')
    login('guest@test.com')

    resp = client.post(f'/events/{event.eventId}/suggest', data=SUGGESTION)
    assert resp.status_code == 302

    saved = EditRequest.query.filter_by(eventId=event.eventId).all()
    assert len(saved) == 1
    assert saved[0].requesterId == guest.userId
    assert saved[0].proposedLocation == 'Student Union'
    assert saved[0].proposedStartTime == datetime(2030, 1, 10, 19, 0)
    assert saved[0].status == 'pending'


def test_no_rsvp_cannot_suggest(client, make_user, login, make_event):
    owner = make_user('owner@test.com')
    make_user('guest@test.com')
    event = make_event(owner)
    login('guest@test.com')

    resp = client.post(f'/events/{event.eventId}/suggest', data=SUGGESTION)
    assert resp.status_code == 302
    assert EditRequest.query.count() == 0


def test_not_going_cannot_suggest(client, make_user, login, make_event, make_rsvp):
    owner = make_user('owner@test.com')
    guest = make_user('guest@test.com')
    event = make_event(owner)
    make_rsvp(event, guest, 'not_going')
    login('guest@test.com')

    resp = client.post(f'/events/{event.eventId}/suggest', data=SUGGESTION)
    assert resp.status_code == 302
    assert EditRequest.query.count() == 0


def test_owner_sees_suggestion(client, make_user, login, make_event, make_rsvp):
    owner = make_user('owner@test.com', name='Olivia')
    guest = make_user('guest@test.com', name='Gabe')
    event = make_event(owner)
    make_rsvp(event, guest, 'going')

    login('guest@test.com')
    client.post(f'/events/{event.eventId}/suggest', data=SUGGESTION)
    client.get('/logout')

    login('owner@test.com')
    page = client.get(f'/events/{event.eventId}').get_data(as_text=True)
    assert 'Suggested Changes' in page
    assert 'Gabe' in page
    assert 'Library closes early that day' in page


def test_guest_does_not_see_suggestions(client, make_user, login, make_event, make_rsvp):
    owner = make_user('owner@test.com')
    guest = make_user('guest@test.com')
    event = make_event(owner)
    make_rsvp(event, guest, 'going')
    login('guest@test.com')

    page = client.get(f'/events/{event.eventId}').get_data(as_text=True)
    assert 'Suggest a Change' in page
    assert 'Suggested Changes' not in page
