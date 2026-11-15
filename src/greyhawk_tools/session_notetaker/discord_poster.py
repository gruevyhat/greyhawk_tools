"""Minimal Discord REST client for posting session notes to a channel.

Talks to the Discord HTTP API directly with a bot token — no gateway
connection, so it fits the notetaker's plain-threads model. Each session gets
one root message in the channel with a thread hanging off it (mirroring the
Slack behavior); if the bot can't create threads, posts fall back to the
channel itself.
"""

import json
import re
import time
from pathlib import Path

import requests

API = "https://discord.com/api/v10"
MAX_LEN = 2000  # Discord's per-message content limit


def to_discord_markdown(text: str) -> str:
    """Convert Slack-style *bold* to Discord **bold**, leaving existing **bold** alone."""
    return re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"**\1**", text)


def split_message(text: str, limit: int = MAX_LEN) -> list[str]:
    """Split text into <= limit chunks, preferring paragraph, then line, then word breaks."""
    chunks = []
    while len(text) > limit:
        cut = -1
        for sep in ("\n\n", "\n", " "):
            cut = text.rfind(sep, 0, limit)
            if cut > 0:
                break
        if cut <= 0:
            cut = limit
        chunks.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    if text:
        chunks.append(text)
    return chunks


class DiscordPoster:
    def __init__(self, token: str, channel_id: str, state_file: Path, session_date: str):
        self.channel_id = channel_id
        self.state_file = state_file
        self.session_date = session_date
        self.headers = {
            "Authorization": f"Bot {token}",
            "User-Agent": "DiscordBot (greyhawk-tools, 1.0)",
        }
        self.thread_id = None
        if state_file.exists():
            try:
                saved = json.loads(state_file.read_text())
                if saved.get("channel") == channel_id:
                    self.thread_id = saved["thread_id"]
            except (OSError, ValueError, KeyError):
                pass

    def _request(self, method: str, path: str, **kwargs) -> dict:
        for _ in range(3):
            r = requests.request(method, API + path, headers=self.headers, timeout=15, **kwargs)
            if r.status_code == 429:
                time.sleep(float(r.json().get("retry_after", 1)))
                continue
            r.raise_for_status()
            return r.json()
        r.raise_for_status()
        return r.json()

    def _ensure_thread(self) -> str:
        """Return the channel/thread id to post into, creating the session thread if needed."""
        if self.thread_id:
            return self.thread_id
        root = self._request(
            "POST", f"/channels/{self.channel_id}/messages",
            json={"content": f"🎲 Session notes — {self.session_date}"},
        )
        try:
            thread = self._request(
                "POST", f"/channels/{self.channel_id}/messages/{root['id']}/threads",
                json={"name": f"Session {self.session_date}", "auto_archive_duration": 1440},
            )
        except requests.HTTPError as e:
            print(f"[!] Discord thread creation failed ({e}); posting to channel", flush=True)
            self.thread_id = self.channel_id  # don't retry (and re-post a root) every update
            return self.thread_id
        self.thread_id = thread["id"]
        self.state_file.write_text(json.dumps({
            "channel": self.channel_id, "thread_id": self.thread_id,
        }))
        return self.thread_id

    def post(self, text: str):
        target = self._ensure_thread()
        for chunk in split_message(to_discord_markdown(text)):
            self._request("POST", f"/channels/{target}/messages", json={"content": chunk})
