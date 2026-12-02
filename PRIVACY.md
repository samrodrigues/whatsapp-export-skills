# Privacy

This applies to the skills and plugins in this repository: the Claude skill (`plugins/whatsapp-export`) and the ChatGPT plugin (`chatgpt/`).

**Your chats stay with your assistant.** The skills are instructions and a parser that run inside the assistant you use (Claude, ChatGPT, or another agent). Your chats are never sent to the author.

**The ChatGPT plugin's export help tools** (`how_to_export`, `fix_export_problem`) are served by Zap2Doc (Codestrom Ltda) at https://zap2doc.com/mcp. A call sends only the phone type, the language and the problem picked from a fixed list; never the chat, its file, your name or your messages. The server keeps no record of calls beyond the hosting provider's standard request logs.

**What happens to your chat:** the export you upload is read in your assistant's session, under that assistant's own privacy policy and data settings (Anthropic for Claude, OpenAI for ChatGPT). The parts of the chat the assistant reads to answer you are processed by that provider like any other file you give it.

**Retention and control:** whatever is kept, and for how long, is decided by your assistant's settings. Delete the conversation or the uploaded file there.

Questions: open an issue at https://github.com/samrodrigues/whatsapp-export-skills/issues.
