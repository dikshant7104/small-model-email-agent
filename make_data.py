"""Creates 100 fake inboxes with answer keys, split into train, val and test.

Run it with: python3 make_data.py
The same SEED always gives the same data.
"""
import json
import random
from datetime import date, timedelta

SEED = 7
SPLITS = {"train": 20, "val": 20, "test": 60}

# Real events per inbox, repeated every 10 inboxes, so every split has the same mix.
EVENT_COUNTS = [0, 1, 1, 1, 2, 2, 2, 2, 3, 3]

# Company names are made by joining a start and an end, such as "Bright" + "moor".
STARTS = ["Bright", "Stone", "Silver", "Cedar", "River", "Amber", "Falcon", "Harbor", "Maple", "Copper",
          "Winter", "Summer", "Granite", "Willow", "Eagle", "Crystal", "Velvet", "Marble", "Thunder", "Meadow"]
ENDS = ["moor", "gate", "field", "worth", "ford", "stead", "brook", "ridge", "wick", "vale"]

# Assessment emails. Some never use the word "assessment".
ASSESSMENTS = [
    ("Your coding assessment", "Please complete the {company} assessment. The deadline is {when}."),
    ("Your OA from {company}", "Your OA link is ready. Please finish it by {when}."),
    ("Next step: online test", "{company} invites you to take an online test. It closes on {when}."),
    ("Coding challenge", "Thanks for applying to {company}. Submit your coding challenge by {when}."),
]

# Interview emails. A phone screen is also an interview.
INTERVIEWS = [
    ("Interview invitation", "{company} would like to interview you on {when}."),
    ("Interview confirmed", "Your interview with {company} is on {when}."),
    ("Phone screen", "A recruiter from {company} will call you for a phone screen on {when}."),
]

# Emails that must NOT appear in the answer.
DISTRACTORS = [
    ("blog@careertips.example", "Ace your next interview", "Read our 10 best interview tips."),
    ("news@techweekly.example", "Is the coding challenge dead?", "This week we look at how companies hire."),
    ("deals@travel.example", "Cheap flights", "Book by {when} and save 30%."),
    ("bank@money.example", "Your statement is ready", "Log in to view your statement."),
    ("shop@parcels.example", "Your order has shipped", "It should arrive on {when}."),
    ("school@courses.example", "Interview skills course", "Our paid course starts on {when}."),
    ("jobs@{domain}.example", "Your application", "{company} will not be moving forward with your application."),
    ("jobs@{domain}.example", "Application received", "Thank you for applying to {company}. We will be in touch."),
    ("jobs@{domain}.example", "Interview cancelled", "The {company} role is closed, so your interview on {when} is cancelled."),
]


def write_date(rng, sent, event):
    """Write the event date in one of several styles."""
    days = (event - sent).days
    styles = [
        event.isoformat(),
        f"{event.day} {event:%B %Y}",
        f"{event:%B} {event.day}",
        f"the date {days} days after this email was sent",
    ]
    if event.weekday() == 4 and sent.weekday() < 4 and days < 5:
        styles.append("this Friday")
    return rng.choice(styles)


def make_email(sender, sent, subject, body):
    return {"from": sender, "date": sent.isoformat(), "subject": subject, "body": body}


def make_event(rng, company, start):
    """Create one real interview or assessment: its emails and its answer."""
    kind = rng.choice(["interview", "assessment"])
    subject, body = rng.choice(INTERVIEWS if kind == "interview" else ASSESSMENTS)
    sent = start + timedelta(days=rng.randint(0, 4))
    event = sent + timedelta(days=rng.randint(2, 14))

    subject = subject.format(company=company)
    body = body.format(company=company, when=write_date(rng, sent, event))
    sender = f"jobs@{company.lower()}.example"
    if rng.random() < 0.25:
        sender = "forward@mailrelay.example"
        subject = "Fwd: " + subject
    emails = [make_email(sender, sent, subject, body)]

    # Sometimes an interview is moved, and only the new date is correct.
    if kind == "interview" and rng.random() < 0.2:
        moved = sent + timedelta(days=1)
        event = event + timedelta(days=rng.randint(1, 5))
        body = f"Your {company} interview has been moved. The new date is {write_date(rng, moved, event)}."
        emails.append(make_email(sender, moved, "Interview rescheduled", body))

    return emails, {"company": company, "type": kind, "date": event.isoformat()}


def make_distractor(rng, company, start, template):
    sender, subject, body = template
    sent = start + timedelta(days=rng.randint(0, 5))
    when = (sent + timedelta(days=rng.randint(2, 14))).isoformat()
    sender = sender.format(domain=company.lower())
    return make_email(sender, sent, subject, body.format(company=company, when=when))


def make_inbox(rng, companies, event_count):
    """Create one inbox with some real events and 3 to 5 distractors."""
    start = date(2027, 1, 4) + timedelta(days=rng.randint(0, 60))
    names = rng.sample(companies, 8)
    emails, answer = [], []

    for _ in range(event_count):
        new_emails, item = make_event(rng, names.pop(), start)
        emails += new_emails
        answer.append(item)

    for template in rng.sample(DISTRACTORS, rng.randint(3, 5)):
        emails.append(make_distractor(rng, names.pop(), start, template))

    rng.shuffle(emails)
    emails.sort(key=lambda email: email["date"])
    emails = [{"id": number, **email} for number, email in enumerate(emails, start=1)]
    return emails, answer


def save(path, data):
    with open(path, "w") as file:
        json.dump(data, file, indent=2)


def main():
    rng = random.Random(SEED)
    companies = [start + end for start in STARTS for end in ENDS]
    rng.shuffle(companies)

    for split, size in SPLITS.items():
        # Each split gets its own companies, so names can't be memorised.
        split_companies = [companies.pop() for _ in range(size * 2)]
        counts = EVENT_COUNTS * (size // len(EVENT_COUNTS))
        rng.shuffle(counts)
        inboxes, answers = {}, {}
        for number, event_count in enumerate(counts, start=1):
            name = f"{split}_{number}"
            inboxes[name], answers[name] = make_inbox(rng, split_companies, event_count)
        save(f"data/{split}_inboxes.json", inboxes)
        save(f"data/{split}_answers.json", answers)
        print(split, len(inboxes), "inboxes")


if __name__ == "__main__":
    main()
