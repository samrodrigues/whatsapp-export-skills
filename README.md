# whatsapp-export-skills

[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A [Claude skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) for **reading WhatsApp chat exports**. Give Claude the `.zip` you get from **Export chat** and ask about the conversation: it converts the export, checks the date format, and answers with **every statement cited by date, time and sender**.

- **Answers and summaries**, each claim pinned to the message it rests on.
- **Timelines** of what was proposed, agreed, paid or promised, with the chat's own words quoted, and the open points listed: questions never answered, promises with no follow-up.
- **Photos, voice messages and documents** pulled out of the export, sorted into folders by kind, sender or month, with an index.
- **iPhone and Android exports** from phones set to Latin-script languages (English, Portuguese, Spanish, German, French, Italian and others), including archives re-zipped by Windows.

```text
You:     Make a timeline of the move from "WhatsApp Chat with Ana Souza.zip".

Claude:  | When             | Who   | What                                    | In their words                                      |
         | ---------------- | ----- | --------------------------------------- | --------------------------------------------------- |
         | 2024-04-02 18:31 | Ana   | Proposes moving on Saturday the 20th    | "What if we move on Saturday the 20th?"             |
         | 2024-04-02 18:40 | Bruno | Accepts and books the van               | "Saturday works, booking it"                        |
         | 2024-04-15 09:12 | Bruno | Van booked for R$ 450, asks for half    | "Van booked, R$ 450, I'll pay and you send me half" |
         | 2024-04-15 09:30 | Ana   | Promises her half by Friday             | "ok, I'll send it by Friday"                        |

         Open points
         - Ana's half (R$ 225): promised by Friday 19 April; on 22 April Bruno asked
           whether she had sent it (20:05) and the chat ends with no reply.
         - Voice message from Ana at 2024-04-02 18:32: not transcribed, content unknown.
```

That output is from a real run of the skill on a synthetic chat.

## Install

### Claude Code

```text
/plugin marketplace add samrodrigues/whatsapp-export-skills
/plugin install whatsapp-export@whatsapp-export-skills
```

Or copy `plugins/whatsapp-export/skills/whatsapp-export` into `~/.claude/skills/`.

### Claude apps (claude.ai, desktop)

Download `whatsapp-export.zip` from the [latest release](https://github.com/samrodrigues/whatsapp-export-skills/releases/latest) and upload it under **Skills** in Claude's settings. Skills need code execution turned on.

### ChatGPT

The same skill is packaged as a ChatGPT plugin in [`chatgpt/`](chatgpt), with a Python parser in place of `npx`, since ChatGPT's sandbox has no network. `scripts/build-chatgpt.sh` builds the ZIP, and each release attaches it as `whatsapp-chat-reader.zip`.

### Other agents that read `SKILL.md`

The skill is the folder [`plugins/whatsapp-export/skills/whatsapp-export`](plugins/whatsapp-export/skills/whatsapp-export): a `SKILL.md` plus three files it reads when needed. Copy it wherever your agent loads skills from.

## How it works

The skill runs [`whatsapp-export-reader`](https://github.com/samrodrigues/whatsapp-export-reader) (`npx -y whatsapp-export-reader`) to turn the export into Markdown with one heading per day, which is what lets Claude cite dates reliably. Where `npx` cannot run, the skill carries the export format so Claude can read the text by hand.

| File | Read when |
| --- | --- |
| [`SKILL.md`](plugins/whatsapp-export/skills/whatsapp-export/SKILL.md) | Always: convert, check the date order, answer with citations |
| [`timeline.md`](plugins/whatsapp-export/skills/whatsapp-export/timeline.md) | The request is a timeline, a chronology, or "what was agreed" |
| [`media.md`](plugins/whatsapp-export/skills/whatsapp-export/media.md) | The request is about photos, voice messages or documents |
| [`format.md`](plugins/whatsapp-export/skills/whatsapp-export/format.md) | `npx` is unavailable |

Two rules the skill holds Claude to:

- **Dates are checked, not assumed.** WhatsApp writes `05/03/2024` without saying whether that is 5 March or 3 May. The skill looks for a date that settles it and asks you when none does.
- **Voice messages are never guessed.** Claude says a voice message was sent at that point and that its content is unknown.

## Voice messages

The skill sees voice messages but cannot hear them. To get them transcribed, ask Claude to extract the `.opus` files and run a speech-to-text tool on them, or turn the export into a PDF with every voice message written out in the conversation at [Zap2Doc](https://zap2doc.com/).

## Privacy

The reader runs on your machine (or in Claude's code sandbox) and makes no network requests. What Claude reads from the chat goes to Anthropic under your Claude plan's terms, as with any file you give it.

## Related

- [`whatsapp-export-reader`](https://github.com/samrodrigues/whatsapp-export-reader): the parser, as a CLI and Node.js library.
- [`whatsapp-export-mcp`](https://github.com/samrodrigues/whatsapp-export-mcp): an MCP server, so Claude Desktop, Cursor and other clients can search and read an export through tools.

## Privacy policy

[PRIVACY.md](PRIVACY.md): nothing is collected; the chat is read inside your assistant's session. Terms: [TERMS.md](TERMS.md).

## License

MIT © Sam Rodrigues
