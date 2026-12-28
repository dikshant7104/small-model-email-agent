def search_email(emails,keyword):
    matches = []
    for email in emails:
        text = email.get('subject', '') + ' ' + email.get('body', '')   
        if keyword.lower() in text.lower():
            matches.append({"id": email.get("id"), "subject": email.get("subject")})
    return matches  

def read_email(emails,email_id):
    for email in emails:
        if email.get("id") == email_id:
            return {"subject": email.get("subject"), "body": email.get("body")}
    return None