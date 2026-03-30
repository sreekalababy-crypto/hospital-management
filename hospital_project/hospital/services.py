from datetime import datetime, timedelta

def generate_slots(start,end):

    slots = []

    current = start

    while start < end:

        slots.append(current)
        current += timedelta(minutes=10)

    return slots
