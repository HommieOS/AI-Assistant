#HOMMIE ASSISTANT

A lightweight desktop assistant with an animated avatar, built to run on a lowend laptop.
The models run in Groq`s cloud; the app is written in python with a WebGL window.

further updates are still in progress

## Features
- Full-body animated avatar: breathing, blinking, gaze, weight shifts and gestures
- Text and push-to-talk voice chat, wit spoken replies
- Files, apps, shell commands,web search, reminders and memory
- Document search, screen reading and batch image watermarking
- Asks for approval before risky actions

## Quick start (Windows Powershell)
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GROQ_API_KEY="Your-Key"( get free key from https://console.groq.com/keys)
python app.py
```
On linux , first install `python3-tk libportaudio2 espeak-ng xdg-utils`, use
`source venv/bin/activate` and  `export GROQ_API_KEY="Uour_key"`.

( get free key from https://console.groq.com/keys) Never commit it
`python assistant.py --cli` runs without the avatar.

## Privacy and Safety
Messages, Voice recordings, screenshots and file content that the assistant uses
are sent to groq.
Approval prompts are a guard, not a sandbox: read each one,
especially shell commands.

## License
MIT