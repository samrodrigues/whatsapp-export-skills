#!/usr/bin/env python3
"""Read a WhatsApp chat export (.zip or .txt) into Markdown or JSON.

Usage: python3 parse_chat.py EXPORT [--format md|json] [--out FILE] [--date-order auto|dmy|mdy|ymd]

Notes about the file (a guessed date order, missing attachments) go to stderr.
Standard library only.
"""
import argparse
import io
import json
import re
import sys
import zipfile

LEADING_MARKS = re.compile("^[‎‏﻿]+")
ODD_SPACES = re.compile("[   ]")

DATE = r"(\d{1,4})[./-] ?(\d{1,2})[./-] ?(\d{2,4})\.?"
TIME = r"(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?(?: ?([AaPp])\.? ?[Mm]\.?)?"
IOS_LINE = re.compile(rf"^\[{DATE},? {TIME}\] (.*)$")
ANDROID_LINE = re.compile(rf"^{DATE},? {TIME} - (.*)$")

IOS_ATTACHMENT = re.compile(r"^<[^<>:：]{1,40}[:：] ?([^\s<>][^<>]*\.[A-Za-z0-9]{2,5})>$")
ANDROID_ATTACHMENT = re.compile(r"^([^\s()][^()]*\.[A-Za-z0-9]{2,5}) \([^()]{1,40}\)$")

OMITTED = {
    "<media omitted>": "media", "image omitted": "image", "gif omitted": "image",
    "video omitted": "video", "audio omitted": "audio", "sticker omitted": "sticker",
    "document omitted": "document", "contact card omitted": "contact",
    "<medien ausgeschlossen>": "media", "bild weggelassen": "image", "video weggelassen": "video",
    "audio weggelassen": "audio", "sticker weggelassen": "sticker",
    "imagem ocultada": "image", "áudio ocultado": "audio", "vídeo omitido": "video",
    "figurinha omitida": "sticker",
}

AUDIO = {"m4a", "mp3", "aac", "amr", "wav", "ogg", "oga"}
IMAGE = {"jpg", "jpeg", "png", "gif", "heic", "webp"}
VIDEO = {"mp4", "mov", "3gp", "avi", "mkv", "webm"}
DOCUMENT = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "csv", "txt", "rtf", "odt"}

MAX_TEXT_BYTES = 512 * 1024 * 1024


def attachment_kind(name):
    base = name.rsplit("/", 1)[-1]
    ext = base.rsplit(".", 1)[-1].lower() if "." in base else ""
    if ext == "opus" or base.upper().startswith("PTT-"):
        return "voice"
    if re.match(r"STK-", base, re.I) or "STICKER-" in base.upper() or ext == "was":
        return "sticker"
    if ext == "vcf":
        return "contact"
    for kind, exts in (("audio", AUDIO), ("image", IMAGE), ("video", VIDEO), ("document", DOCUMENT)):
        if ext in exts:
            return kind
    return "other"


def open_export(path, warnings):
    """Returns (chat text, title, {file name: size})."""
    with open(path, "rb") as fh:
        data = fh.read()
    if not data.startswith(b"PK"):
        return data.decode("utf-8", "replace"), path.rsplit("/", 1)[-1].rsplit(".", 1)[0], {}
    archive = zipfile.ZipFile(io.BytesIO(data))
    infos = [i for i in archive.infolist() if not i.is_dir()]
    texts = [i for i in infos if i.filename.lower().endswith(".txt")]
    if not texts:
        inner = [i for i in infos if i.filename.lower().endswith(".zip")]
        if len(inner) == 1:
            warnings.append("The export was zipped a second time; read the inner archive.")
            archive = zipfile.ZipFile(io.BytesIO(archive.read(inner[0])))
            infos = [i for i in archive.infolist() if not i.is_dir()]
            texts = [i for i in infos if i.filename.lower().endswith(".txt")]
    if not texts:
        raise SystemExit("No chat text (.txt) in this archive. Is it a WhatsApp export?")
    chat = next((i for i in texts if i.filename.rsplit("/", 1)[-1] == "_chat.txt"), None)
    chat = chat or max(texts, key=lambda i: i.file_size)
    if chat.file_size > MAX_TEXT_BYTES:
        raise SystemExit("The chat text is larger than 512 MiB.")
    if any(i.compress_type == 9 for i in infos):
        raise SystemExit(
            "This archive uses Deflate64 (compression type 9): it was re-zipped with Windows Explorer. "
            "Upload the original .zip from WhatsApp, or just the .txt inside it."
        )
    text = archive.read(chat).decode("utf-8", "replace")
    base = chat.filename.rsplit("/", 1)[-1]
    title = None if base == "_chat.txt" else base[:-4]
    files = {i.filename.rsplit("/", 1)[-1]: i.file_size for i in infos if i is not chat}
    return text, title, files


def match_header(line):
    m = IOS_LINE.match(line)
    platform = "ios" if m else "android"
    m = m or ANDROID_LINE.match(line)
    if not m:
        return None
    g = m.groups()
    stamp = dict(a=int(g[0]), b=int(g[1]), c=int(g[2]), a_digits=len(g[0]), c_digits=len(g[2]),
                 hour=int(g[3]), minute=int(g[4]), second=int(g[5] or 0),
                 meridiem=g[6].lower() if g[6] else None)
    return platform, stamp, g[7]


def resolve_date_order(stamps, warnings):
    if any(s["a_digits"] == 4 for s in stamps):
        return "ymd"
    if any(s["a"] > 12 for s in stamps):
        return "dmy"
    if any(s["b"] > 12 for s in stamps):
        return "mdy"
    guess = "mdy" if any(s["meridiem"] for s in stamps) else "dmy"
    warnings.append(
        f"No date in the chat has a day above 12, so the date order is a guess "
        f"({'month' if guess == 'mdy' else 'day'} first). Ask the user and rerun with --date-order."
    )
    return guess


def to_timestamp(s, order):
    if order == "ymd":
        year, month, day = s["a"], s["b"], s["c"]
    elif order == "dmy":
        day, month, year = s["a"], s["b"], s["c"]
    else:
        month, day, year = s["a"], s["b"], s["c"]
    if order != "ymd" and s["c_digits"] == 2:
        year += 2000
    hour = s["hour"]
    if s["meridiem"] == "a" and hour == 12:
        hour = 0
    if s["meridiem"] == "p" and hour < 12:
        hour += 12
    if not (1 <= month <= 12 and 1 <= day <= 31 and hour <= 23 and s["minute"] <= 59 and s["second"] <= 59):
        return None
    return f"{year}-{month:02d}-{day:02d}T{hour:02d}:{s['minute']:02d}:{s['second']:02d}"


def split_sender(body):
    at = body.find(": ")
    if 0 < at <= 100 and "\n" not in body[:at]:
        return body[:at], body[at + 2:]
    first, _, rest = body.partition("\n")
    bare = re.match(r"^([^:\n]{1,100}):$", first)
    if bare:
        return bare.group(1), rest
    return None, body


def parse(text, files, title, date_order="auto"):
    warnings = []
    raw = []
    platforms = {"ios": 0, "android": 0}
    for original in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = ODD_SPACES.sub(" ", LEADING_MARKS.sub("", original))
        header = match_header(line)
        if header:
            platforms[header[0]] += 1
            raw.append({"stamp": header[1], "body": header[2]})
        elif raw:
            raw[-1]["body"] += "\n" + original
    if not raw:
        raise SystemExit("No WhatsApp message lines found in this file.")

    order = date_order if date_order != "auto" else resolve_date_order([r["stamp"] for r in raw], warnings)
    messages, participants, bad = [], [], 0
    for r in raw:
        ts = to_timestamp(r["stamp"], order)
        if not ts:
            bad += 1
            continue
        sender, body = split_sender(r["body"])
        body = body.rstrip()
        first_raw, _, rest = body.partition("\n")
        first = LEADING_MARKS.sub("", first_raw).strip()
        msg = {"index": len(messages), "timestamp": ts, "sender": sender,
               "text": LEADING_MARKS.sub("", body), "system": sender is None}
        attached = IOS_ATTACHMENT.match(first) or ANDROID_ATTACHMENT.match(first)
        if attached:
            name = attached.group(1).strip()
            size = files.get(name.rsplit("/", 1)[-1])
            msg["attachment"] = {"name": name, "kind": attachment_kind(name), "inExport": size is not None}
            if size is not None:
                msg["attachment"]["size"] = size
            msg["text"] = rest.strip()
        elif first.lower() in OMITTED:
            msg["omittedMedia"] = OMITTED[first.lower()]
            msg["text"] = ""
        elif LEADING_MARKS.match(first_raw) and sender is not None and not rest:
            msg["system"] = True
        if not msg["system"] and sender and sender not in participants:
            participants.append(sender)
        messages.append(msg)

    if bad:
        warnings.append(f"{bad} line(s) had an impossible date or time for the {order} order and were skipped.")
    missing = sum(1 for m in messages if m.get("attachment") and not m["attachment"]["inExport"])
    if missing:
        warnings.append(f"{missing} attachment(s) are named in the chat but not in the export.")
    return {"title": title, "platform": "ios" if platforms["ios"] >= platforms["android"] else "android",
            "dateOrder": order, "participants": participants, "messages": messages, "warnings": warnings}


def describe(m):
    a = m.get("attachment")
    if a:
        label = "voice message" if a["kind"] == "voice" else a["kind"]
        missing = "" if a["inExport"] else ", not in export"
        return f"[{label}: {a['name']}{missing}]" + (f" {m['text']}" if m["text"] else "")
    if m.get("omittedMedia"):
        return f"[{m['omittedMedia']} omitted by the export]"
    return m["text"]


def to_markdown(chat):
    out = [f"# {chat['title'] or 'WhatsApp chat'}", ""]
    if chat["participants"]:
        out += [f"Participants: {', '.join(chat['participants'])}", ""]
    day = None
    for m in chat["messages"]:
        date, time = m["timestamp"].split("T")
        if date != day:
            day = date
            out += [f"## {date}", ""]
        body = describe(m).replace("\n", "  \n")
        out.append(f"*{time[:5]} {body}*" if m["system"] else f"**{time[:5]} {m['sender']}:** {body}")
        out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("export")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out")
    ap.add_argument("--date-order", choices=["auto", "dmy", "mdy", "ymd"], default="auto")
    args = ap.parse_args()
    open_warnings = []
    text, title, files = open_export(args.export, open_warnings)
    chat = parse(text, files, title, args.date_order)
    chat["warnings"] = open_warnings + chat["warnings"]
    output = json.dumps(chat, ensure_ascii=False, indent=2) if args.format == "json" else to_markdown(chat)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(output)
    else:
        sys.stdout.write(output)
    for w in chat["warnings"]:
        print(f"note: {w}", file=sys.stderr)


if __name__ == "__main__":
    main()
