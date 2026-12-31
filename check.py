import assistant as core


def step(name, action):
    try:
        print(f"[ OK ] {name}: {action()}")
    except (Exception, SystemExit) as e:
        print(f"[FAIL] {name}: {e}")


def database():
    core.sql("SELECT id, due, note FROM reminders LIMIT 1")
    return "reminders table ready"

def chat():
    core.client = core.make_client()
    r = core.client.chat.completions.create(
        model=core.CHAT_MODEL,
        messages=[{"role": "user", "content": "Reply with: ready"}])
    return r.choices[0].message.content


def mic():
    input("Press Enter, then speak...")
    return f"I heard: {core.listen()}"


step("Database", database)
step("Chat", chat)
step("Microphone", mic)
print("Spoken replies: run python assistant.py, tick Speak, say hello.")