from datetime import datetime, timedelta

def generate_slots():

    start = datetime.strptime("09:00", "%H:%M")
    end = datetime.strptime("17:00", "%H:%M")

    slots = []

    current = start

    while current < end:

        slots.append(current.strftime("%H:%M"))

        current = current + timedelta(minutes=10)

    return slots