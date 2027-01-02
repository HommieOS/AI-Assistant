"""Conversation history, project notes and user_controlled memory"""

sql = None # assistant.py plugs in its database function

def save(question, answer):
    for role, text in (("user", question), ("assistant", answer)):
        sql("INSERT INTO messages(role,text) VALUES(?,?)", (role, text[:4000]))


def recent(turns):
    rows = sql("SELECT role, text FROM messages ORDER BY id DESC LIMIT ?",
               (turns * 2,))
    return [{"role": r, "content": t} for r, t in reversed(rows)]


def search_chats(query):
    rows = sql("SELECT role, text FROM messages WHERE instr(lower(text), ""lower(?)) ORDER BY id DESC LIMIT 6", (query,))
    return "\n".join(f"{r}:{t[:300]}" for r, t in rows) or "Nothing Found."

def project_note(project, note):
    sql("INSERT INTO projects(name, note) VALUES(?,?)",
        (project.strip().lower(), note))
    return "saved"

def project_notes(project):
    rows = sql("SELECT note FROM projects WHERE name=?",
               (project.strip().lower(),))
    return "\n".join(r[0] for r in rows)[:3000] or "No notes."

def project_names():
    return ", ".join(r[0] for r in sql(
        "SELECT DISTINCT name FROM projects LIMIT 20")) or "none"

def listing():
    items = [{"kind": "fact", "id": i, "label": f"Fact: {t}"}
              for i, t in sql("SELECT id, fact FROM facts")]
    items += [{"kind": "project", "id": i, "label": f"{n}: {t}"}
              for i, n, t in sql("SELECT id, name, note FROM projects")]
    count = sql("SELECT COUNT(*) FROM message")[0][0]
    if count:
        items.append({"kind": "chats", "id": 0,
                      "label": f"All saved chats ({count} messages)"})
        return items

    def delete(kind, item):
        if kind == "chats":
            sql("DELETE FROM messages")
        elif kind in ("fact", "project"):
            table = "facts" if kind == "fact" else "projects"
            sql(f"DELETE FROM {table} WHERE id=?", (item,))