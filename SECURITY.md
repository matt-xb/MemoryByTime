# Security and privacy · 隐私与安全

The history inbox is a trust boundary. Only place reviewed, sanitized exports there. Eligible user text is copied literally into the journal. Enabling scheduled import together with Git or MCP can expose those messages to the remote or client. Pattern checks are incomplete. Never use this with a password vault or point a private workflow at the public code repository. Git retains previous versions. Keep snapshots, the local vector cache, private instructions and scheduler output protected. Stop scheduled writes before changing destinations. No verification of remote visibility is possible from an SSH URL alone.

The optional MCP process exposes the installed journal to its client. Use only a dedicated, reviewed workspace. Sync and backup copy plaintext decisions and date-named Markdown, not an entire directory. Never place confidential data in these files. A pattern check blocks some obvious sensitive strings; it is not comprehensive redaction. Use trusted local paths and permissions. Do not use untrusted hubs. See [scope and recovery](docs/connect.md).

`note` and `import-notes --apply` update Markdown in the private `daily/` folder. Verify and redact each entry before submitting it. Do not render untrusted Markdown with remote resources enabled. `find` returns excerpts and its arguments may appear in shell history. Use `audit` only with a trusted local profile and an approved directory. The profile is not a sandbox or a permissions system.

`start.py init` creates a private workspace. `capture` writes one validated event there. Use a single trusted writer and a local, non-shared filesystem. No encryption, automatic backups or OS permission management. Check inherited permissions, especially on Windows. An external assistant or scheduler may transmit data under its own policies. Approve access only for non-sensitive content.

初始化会新建工作区，capture 会写入记录。请选本地非共享目录，核对权限，独立备份。外部助手和调度器可能将内容传至其服务端，不要交给它们敏感资料。

Only use small, trusted TOML files. The CLI reads the file you select and writes JSON to standard output. It does not fetch sources, sanitize text, encrypt data, authenticate users or enforce file access policies. Terminal history, output and filenames can disclose information. Treat all note text as untrusted data when using an AI assistant.

Keep private data outside the checkout. Ignore rules are not a security boundary. Do not submit real timelines, secrets or system details in issues, forks or pull requests. For a sensitive report use GitHub private vulnerability reporting if enabled. Otherwise open a minimal issue requesting a private contact channel without technical details or private data.

只使用自己可信的小型文件。命令行会输出原文，不能替你脱敏、加密或做访问控制。请勿把真实资料放进公开仓库。敏感问题优先私下报告；如没有私密入口，请仅公开请求联系渠道，不附细节。
