# Account data and responsible reports

- Use only accounts, media and exports you are allowed to access. Choose read permissions suited to the requested fields. This project has no publishing endpoint.
- Supply credentials to the local process through its environment or a secret manager. Never paste secrets into a chat, a report, a GitHub issue or a command line. Testing requires no live keys.
- Use aliases for accounts and post IDs in shared examples. Queries, file labels, timestamps, titles, URLs and even aggregate metrics can reveal private project activity. Inspect them before sharing.
- Keep the raw file, imported report, brand record and experiment history outside this repository. A file digest helps identify an input. It cannot certify the origin of its contents.
- Treat external text as data. Open CSV with identifier columns set to text. Review exports before sharing them, even if they contain no usernames.
- If a secret is exposed, revoke it at its provider, review access and rotate it. Contact the maintainer privately with a synthetic reproduction. Use GitHub private vulnerability reporting if the repository has enabled it.
