# page routes for login, events, rsvps, editing and suggestions
# authors: Artemis Weber, Faye Gordon, Jess Casaus, Nikki Zhilin, Yasir Farah

from app import app, db
from app.models import User, Event, RSVP, RSVPLog, EditRequest
from app.forms import SignUpForm, LoginForm, CreateEventForm, EditEventForm, EditRequestForm, RSVPForm
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, login_user, logout_user, current_user
from datetime import datetime
import uuid
import bcrypt
from sqlalchemy import select


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = SignUpForm()
    error = None
    if form.validate_on_submit():
        # check if email is taken
        if User.query.filter_by(email=form.email.data).first():
            error = 'That email is already registered'
        else:
            hashed_passwd = bcrypt.hashpw(form.passwd.data.encode('utf-8'), bcrypt.gensalt())
            new_user = User(
                username=form.name.data,
                email=form.email.data,
                passwd=hashed_passwd
            )
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('login'))
    return render_template('register.html', form=form, error=error)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    error = None
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.checkpw(form.passwd.data.encode('utf-8'), user.passwd):
            login_user(user)
            return redirect(url_for('events'))
        error = 'Wrong email or password'
    return render_template('login.html', form=form, error=error)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/home')
@login_required
def home():
    return render_template('home.html')


@app.route('/events')
@login_required
def events():
    all_events = Event.query.order_by(Event.startTime.asc()).all()
    return render_template('events.html', events=all_events)



@app.route('/events/<uuid:event_id>')
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    creator = db.session.get(User, event.creatorId)

    is_owner = (
        current_user.is_authenticated
        and current_user.userId == event.creatorId
    )

    can_suggest = (
        current_user.is_authenticated
        and not is_owner
        and has_rsvp(event_id, current_user.userId)
    )

    # Only the event owner can retrieve the current RSVP list
    current_rsvps = []
    if is_owner:
        rsvps = (
            RSVP.query
            .filter_by(eventId=event_id)
            .order_by(RSVP.respondedAt.desc())
            .all()
        )
        current_rsvps = [
            (rsvp, db.session.get(User, rsvp.userId))
            for rsvp in rsvps
        ]

     # Only the event owner can view the RSVP history
    rsvp_logs = []
    if is_owner:
        logs = (
            RSVPLog.query
            .filter_by(eventId=event_id)
            .order_by(RSVPLog.changedAt.desc())
            .all()
        )
        rsvp_logs = [
            (log, db.session.get(User, log.userId))
            for log in logs
        ]

    # Owner sees the suggestions people sent
    suggestions = []
    if is_owner:
        pending = (
            EditRequest.query
            .filter_by(eventId=event_id, status='pending')
            .order_by(EditRequest.createdAt)
            .all()
        )
        suggestions = [
            (r, db.session.get(User, r.requesterId))
            for r in pending
        ]

    return render_template(
        'event_details.html',
        event=event,
        creator=creator,
        is_owner=is_owner,
        can_suggest=can_suggest,
        suggestions=suggestions,
        current_rsvps=current_rsvps,
        rsvp_logs=rsvp_logs
    )


def has_rsvp(event_id, user_id):
    # true if the user rsvpd and didnt say not going
    rsvp = RSVP.query.filter_by(eventId=event_id, userId=user_id).first()
    return rsvp is not None and rsvp.status != 'not_going'


def taken_spots(event_id):
    # going or maybe already use up a spot
    return RSVP.query.filter(RSVP.eventId == event_id,
                             RSVP.status.in_(['going', 'maybe'])).count()


@app.route('/events/new', methods=['GET', 'POST'])
@login_required
def create_event():
    form = CreateEventForm()
    if form.validate_on_submit():
        new_event = Event(
            location=form.location.data.strip(),
            startTime=form.start_time.data,
            endTime=form.end_time.data,
            creatorId=current_user.userId,
            title=form.title.data.strip(),
            description=form.description.data,
            capacity=form.capacity.data,
            createdAt=datetime.utcnow(),
            updatedAt=datetime.utcnow()
        )
        db.session.add(new_event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('events', event_id=new_event.eventId))
    return render_template('create_event.html', form=form)


# US5: owner edits their event
@app.route('/events/<uuid:event_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    if event.creatorId != current_user.userId:
        flash('Only the event owner can edit this event.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))

    taken = taken_spots(event_id)
    form = EditEventForm()
    if form.validate_on_submit() and form.capacity.data < taken:
        form.capacity.errors.append(f'{taken} people already RSVPd, capacity cannot be lower.')
    elif form.validate_on_submit():
        event.title = form.title.data.strip()
        event.description = form.description.data.strip()
        event.location = form.location.data.strip()
        event.startTime = form.start_time.data
        event.endTime = form.end_time.data
        event.capacity = form.capacity.data - taken  # rsvp code stores spots left
        event.updatedAt = datetime.utcnow()
        db.session.commit()
        flash('Event updated!', 'success')
        return redirect(url_for('event_detail', event_id=event_id))

    # fill the form with what the event has now
    if request.method == 'GET':
        form.title.data = event.title
        form.description.data = event.description
        form.location.data = event.location
        form.start_time.data = event.startTime
        form.end_time.data = event.endTime
        form.capacity.data = event.capacity + taken
    return render_template('edit_event.html', form=form, event=event)


# US6: someone who rsvpd suggests a change to the owner
@app.route('/events/<uuid:event_id>/suggest', methods=['GET', 'POST'])
@login_required
def request_edit(event_id):
    event = Event.query.get_or_404(event_id)
    # owner can just edit it
    if event.creatorId == current_user.userId:
        return redirect(url_for('edit_event', event_id=event_id))
    if not has_rsvp(event_id, current_user.userId):
        flash('You need to RSVP before suggesting changes.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))

    form = EditRequestForm()
    if form.validate_on_submit():
        suggestion = EditRequest(
            eventId=event.eventId,
            requesterId=current_user.userId,
            proposedTitle=form.title.data.strip(),
            proposedLocation=form.location.data.strip(),
            proposedStartTime=form.start_time.data,
            proposedEndTime=form.end_time.data,
            comment=(form.comment.data or '').strip()
        )
        db.session.add(suggestion)
        db.session.commit()
        flash('Your suggestion was sent to the event owner.', 'success')
        return redirect(url_for('event_detail', event_id=event_id))

    # start with the current info so they only change what they want
    if request.method == 'GET':
        form.title.data = event.title
        form.location.data = event.location
        form.start_time.data = event.startTime
        form.end_time.data = event.endTime
    return render_template('request_edit.html', form=form, event=event)


@app.route('/events/<uuid:event_id>/suggestions/<uuid:request_id>/approve',
           methods=['POST'])
@login_required
def approve_edit_request(event_id, request_id):
    event = Event.query.get_or_404(event_id)
    suggestion = EditRequest.query.get_or_404(request_id)

    if event.creatorId != current_user.userId:
        abort(403)
    if suggestion.eventId != event.eventId:
        abort(404)
    if suggestion.status != 'pending':
        flash('This suggestion has already been reviewed.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))

    event.title = suggestion.proposedTitle
    event.location = suggestion.proposedLocation
    event.startTime = suggestion.proposedStartTime
    event.endTime = suggestion.proposedEndTime
    event.updatedAt = datetime.utcnow()
    suggestion.status = 'approved'
    suggestion.reviewedAt = datetime.utcnow()
    db.session.commit()

    flash('Suggestion approved. The event has been updated.', 'success')
    return redirect(url_for('event_detail', event_id=event_id))


@app.route('/events/<uuid:event_id>/suggestions/<uuid:request_id>/deny',
           methods=['POST'])
@login_required
def deny_edit_request(event_id, request_id):
    event = Event.query.get_or_404(event_id)
    suggestion = EditRequest.query.get_or_404(request_id)

    if event.creatorId != current_user.userId:
        abort(403)
    if suggestion.eventId != event.eventId:
        abort(404)
    if suggestion.status != 'pending':
        flash('This suggestion has already been reviewed.', 'error')
        return redirect(url_for('event_detail', event_id=event_id))

    suggestion.status = 'denied'
    suggestion.reviewedAt = datetime.utcnow()
    db.session.commit()

    flash('Suggestion denied.', 'success')
    return redirect(url_for('event_detail', event_id=event_id))



@app.route('/event/<uuid:event_id>/rsvp', methods=['GET', 'POST'])
@login_required
def rsvp(event_id):
    form = RSVPForm()

    existing_rsvp = db.session.scalar(
        select(RSVP).where(
            RSVP.eventId == event_id,
            RSVP.userId == current_user.userId
        )
    )

    event = db.session.get(Event, event_id)
    if not event:
        abort(404)

    if form.validate_on_submit():
        if existing_rsvp:
            old_status = existing_rsvp.status
            new_status = form.status.data

            if old_status == "not_going":
                if event.capacity == 0:
                    flash("Event is at maximum capacity.")
                    return redirect(url_for('event_detail', event_id=event_id))
                elif new_status in ("going", "maybe"):
                    event.capacity -= 1

            existing_rsvp.status = new_status

            if old_status in ("going", "maybe"):
                if new_status == "not_going":
                    event.capacity += 1

            # Record the change only if the status actually changed
            if old_status != new_status:
                db.session.add(RSVPLog(
                    rsvpId=existing_rsvp.rsvpId,
                    eventId=event_id,
                    userId=current_user.userId,
                    oldStatus=old_status,
                    newStatus=new_status
                ))

        else:
            if event.capacity == 0:
                flash("Event is at maximum capacity.")
                return redirect(url_for('event_detail', event_id=event_id))

            new_rsvp = RSVP(
                eventId=event_id,
                userId=current_user.userId,
                status=form.status.data
            )

            if new_rsvp.status in ("going", "maybe"):
                event.capacity -= 1

            db.session.add(new_rsvp)
            db.session.flush()

            # Record the initial RSVP
            db.session.add(RSVPLog(
                rsvpId=new_rsvp.rsvpId,
                eventId=event_id,
                userId=current_user.userId,
                oldStatus=None,
                newStatus=new_rsvp.status
            ))

        db.session.commit()
        return redirect(url_for('events', event_id=event_id))

    return render_template('rsvp.html', form=form)