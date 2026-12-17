"""One text-only request to a Chat Completions or Anthropic Messages endpoint."""
import json
import os
import subprocess
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # Never forward credentials.


def request(model, system, prompt):
    settings = model["settings"].copy()
    protocol = settings.pop("protocol")
    endpoint = settings.pop("endpoint")
    key = os.environ[settings.pop("key_env")]
    url = urllib.parse.urlsplit(endpoint)
    if (url.scheme != "https" and not (url.scheme == "http" and url.hostname in
                                       ("localhost", "127.0.0.1", "::1"))) or url.username or url.query:
        raise ValueError("Use HTTPS or loopback HTTP without embedded credentials")
    if protocol not in ("chat", "messages") or not settings.keys() <= {
            "temperature", "top_p", "max_tokens", "max_completion_tokens", "reasoning_effort"}:
        raise ValueError("Unsupported protocol or generation settings")
    if not any(type(settings.get(k)) is int and settings[k] > 0
               for k in ("max_tokens", "max_completion_tokens")):
        raise ValueError("Set a positive output token limit")
    messages = [dict(role="user", content=prompt)]
    body = dict(settings, model=model["id"], messages=messages)
    headers = {"Content-Type": "application/json"}
    if protocol == "messages":
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        if system:
            body["system"] = system
    else:
        headers["Authorization"] = "Bearer " + key
        if system:
            messages.insert(0, dict(role="system", content=system))
    return urllib.request.Request(endpoint, json.dumps(body).encode(), headers)


def parse(protocol, response):
    usage = response["usage"]
    if protocol == "messages":
        if response["stop_reason"] != "end_turn":
            raise ValueError("Incomplete Messages response")
        output = "".join(b["text"] for b in response["content"] if b["type"] == "text")
        inputs = sum(usage.get(k, 0) for k in (
            "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        return dict(output=output, model_calls=1, input_tokens=inputs,
                    output_tokens=usage["output_tokens"], reasoning_tokens=None)
    choice = response["choices"][0]
    if choice["finish_reason"] != "stop":
        raise ValueError("Incomplete Chat Completions response")
    details = usage.get("completion_tokens_details") or {}
    return dict(output=choice["message"]["content"], model_calls=1,
                input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"],
                reasoning_tokens=details.get("reasoning_tokens"))


def complete(model, system, prompt):
    req = request(model, system, prompt)
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=300) as response:
        return parse(model["settings"]["protocol"], json.load(response))


def instructions(manifest, variant):
    if variant == "none":
        return ""
    exp = manifest["config"]["experiment"]
    frozen = variant == "baseline" and not exp["baseline_revision"]
    folder = "tests/anti-slop/baseline" if frozen else "skills/anti-slop"
    revision = manifest["revisions"][variant]
    files = ("SKILL.md", "references/english.md", "references/french.md")
    return "\n\n".join(f"## {path}\n" + subprocess.check_output(
        ["git", "show", f"{revision}:{folder}/{path}"]).decode() for path in files)
