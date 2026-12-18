# Coding Agent Rules

These rules apply to every coding-agent task in this project.

1. Keep the code simple, readable, and suitable for a student to explain line by line.
2. Use comments only when they help explain a non-obvious choice. Write comments in plain English.
3. Never put API keys, passwords, tokens, or other secrets in source code, examples, screenshots, logs, or commits. Read secrets from `.env` locally or deployment secrets. Keep `.env` out of Git.
4. Change only the files named in the current prompt. If another file must change, explain why and ask for approval before changing it.
5. Do not add packages or change the agreed technology stack without asking first. Use only the dependencies already approved in the SRS.
6. Do not open, fetch, resolve, scan, or contact URLs submitted by users. Analyze submitted URLs as text only.
7. Use parameterized SQL for every value. Never concatenate user input into SQL.
8. Use public or synthetic sample data only. Do not ask for or store real passwords, OTPs, payment details, or unnecessary personal information.
9. Report errors clearly. Do not silently ignore failures or return invented results that look successful.
10. Preserve the advisory-only nature of PhishShield. Never say a message or URL is guaranteed safe or conclusively malicious.
11. Before editing, explain the plan and wait for the user's "yes". After editing, explain every change line by line and give exact test steps.
12. Run the smallest relevant test after each change and report the actual result.
