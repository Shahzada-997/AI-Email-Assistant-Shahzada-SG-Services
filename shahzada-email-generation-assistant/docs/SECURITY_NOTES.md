# Security Notes

- API keys pasted in the sidebar are hidden by default.
- The **Show key while typing** option is only for private local use.
- The app can save a key to a local `.env` file only when the user clicks the save button.
- The setup helper also writes only one local `.env` file.
- `.env` is ignored by Git and must not be uploaded.
- Generated reports do not include API keys.
- Custom endpoints must use HTTPS.
- If a key is exposed accidentally, revoke it from the provider dashboard immediately.
