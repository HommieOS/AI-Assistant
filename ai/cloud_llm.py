"""Model adapter: every chat request goes through this file."""


def stream_chat(client, model, messages, tools, max_tokens,
                stop=None, on_text=None):
    """Return (text, tool_calls, tokens) while streaming the text."""
    stream = client.chat.completions.create(
        model=model, messages=messages, tools=tools, max_tokens=max_tokens,
        stream=True, stream_options={"include_usage": True})
    text, calls, tokens = "", {}, 0
    for chunk in stream:
        if stop and stop.is_set():
            stream.close()
            raise InterruptedError("cancelled")
        extra = (chunk.model_extra or {}).get("x_groq") or {}
        usage = chunk.usage or extra.get("usage")
        if usage:
            get = usage.get if isinstance(usage, dict) else usage.__dict__.get
            tokens = get("total_tokens") or tokens
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        if delta.content:
            text += delta.content
            if on_text:
                on_text(delta.content)
        for part in delta.tool_calls or []:
            call = calls.setdefault(part.index, {
                "id": "", "type": "function",
                "function": {"name": "", "arguments": ""}})
            call["id"] = part.id or call["id"]
            if part.function:
                call["function"]["name"] += part.function.name or ""
                call["function"]["arguments"] += part.function.arguments or ""
    return text, [calls[i] for i in sorted(calls)], tokens