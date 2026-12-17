"""Qabul vaqtlarini hisoblash."""
from datetime import datetime, time, timedelta

from django.utils import timezone

from .models import Appointment

WORK_START, WORK_END = time(9), time(17)
LUNCH_START, LUNCH_END = time(13), time(14)
SLOT_MINUTES = 30
SUNDAY = 6


def all_slots():
    slots = []
    current = datetime.combine(datetime.min, WORK_START)
    while current.time() < WORK_END:
        if not LUNCH_START <= current.time() < LUNCH_END:
            slots.append(current.time())
        current += timedelta(minutes=SLOT_MINUTES)
    return slots


def free_slots(doctor, date):
    """Shifokorning shu kundagi bo'sh vaqtlari."""
    now = timezone.localtime()
    if date < now.date() or date.weekday() == SUNDAY:
        return []
    busy = set(
        doctor.appointments.filter(date=date)
        .exclude(status=Appointment.Status.CANCELLED)
        .values_list("time", flat=True)
    )
    return [
        slot
        for slot in all_slots()
        if slot not in busy and (date > now.date() or slot > now.time())
    ]
