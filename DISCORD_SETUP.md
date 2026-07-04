# 🤖 Discord Integration — Complete Setup Tutorial

This guide walks you from zero to a working Discord integration: you'll create a bot, get its **Bot Token**, get a **Channel ID**, wire both into the app, and test the automatic report delivery.

You need two values total:

| Value | Looks like | Where it comes from |
|---|---|---|
| **Bot Token** | `YOUR_DISCORD_BOT_TOKEN` | Discord Developer Portal → your app → Bot |
| **Channel ID** | `YOUR_DISCORD_CHANNEL_ID` (17–19 digits) | Right-click a channel in Discord (with Developer Mode on) |

> **Note for the assignment:** the evaluator will provide their own Bot Token + Channel ID for the final submission. This tutorial lets you create your **own test bot** so you can verify everything works first. The steps are identical for them.

---

## Part 1 — Create a Discord server (skip if you have one)

You need a server where the bot can post.

1. Open Discord (app or https://discord.com/app), log in.
2. In the left server list click the **"+"** button → **"Create My Own"** → **"For me and my friends"**.
3. Name it anything, e.g. `research-ai-test` → **Create**.
4. It comes with a `#general` text channel — that's all we need.

---

## Part 2 — Create the bot & get the Bot Token

1. Go to the **Discord Developer Portal**: https://discord.com/developers/applications
   (log in with the same Discord account).
2. Click **"New Application"** (top right).
3. Name: `Research AI Bot` → agree to ToS → **Create**.
4. In the left menu of your new application, click **"Bot"**.
5. You'll see the bot's profile. Click **"Reset Token"** → confirm (enter 2FA code if your account has 2FA).
6. The **token is now displayed once** — click **Copy**. ⚠️ Save it somewhere safe immediately; after you leave this page you can never view it again, only reset it (resetting invalidates the old one).

That copied string is your **Bot Token**.

### Token safety rules

- Treat it like a password — anyone with the token controls your bot.
- Never commit it to git. In this app it lives in localStorage (sidebar) or `backend/.env` — both are safe.
- If Discord detects a token in a public repo, they **auto-revoke it** and the integration silently breaks. If that happens, just Reset Token again.

### Settings on the Bot page you do NOT need to touch

- **Privileged Gateway Intents** (Presence / Server Members / Message Content): leave all **OFF**. We only *send* messages via the REST API; we never read anything.
- **Public Bot**: can stay on or off, doesn't matter for this use.

---

## Part 3 — Invite the bot to your server

The token alone isn't enough — the bot must be a *member* of the server that owns the channel.

1. Still in the Developer Portal, left menu → **"OAuth2"**.
2. Scroll to **"OAuth2 URL Generator"**.
3. Under **Scopes** check: ☑ **`bot`**
4. A **"Bot Permissions"** panel appears below. Check exactly these three:
   - ☑ **View Channels**
   - ☑ **Send Messages**
   - ☑ **Attach Files**  ← *required for the PDF upload*
5. Copy the **Generated URL** at the bottom (looks like `https://discord.com/oauth2/authorize?client_id=…&permissions=52224&scope=bot`).
6. Open that URL in your browser → select your server from the dropdown → **Continue** → **Authorise**.
7. Check Discord: the bot now appears in the server's member list (offline is fine — it never needs to be "online", we use the REST API).

---

## Part 4 — Get the Channel ID

Channel IDs are hidden until you enable Developer Mode:

1. In Discord: **User Settings** (gear icon, bottom left) → **Advanced** → toggle **Developer Mode ON**.
2. Close settings. In your server, **right-click the text channel** you want reports in (e.g. `#general`).
3. Click **"Copy Channel ID"** (bottom of the context menu).
4. You get a number like `1187654321098765432` — that's your **Channel ID**.

⚠️ Common mix-ups:
- Copy **Channel** ID, not **Server** ID (right-clicking the server name gives the server ID — wrong one).
- It must be a **text channel** in the server the bot was invited to.

---

## Part 5 — Configure the app

Open the app → left sidebar → **DISCORD** tab:

| Field | Value |
|---|---|
| **Bot Token** | paste the token from Part 2 |
| **Channel ID** | paste the ID from Part 4 |
| **Full Name** | your name (goes in the Discord message as Applicant Name) |
| **Email Address** | your email (Applicant Email in the message) |

Click **"Save Discord Config"** → button flashes **Saved ✓**. Config persists in your browser (localStorage), so it survives refreshes.

**Alternative (server-side default):** add to `backend/.env` (or Vercel env vars):

```env
DISCORD_BOT_TOKEN=your-bot-token
DISCORD_CHANNEL_ID=your-channel-id
```

Sidebar values override the env values. Applicant name/email always come from the sidebar.

---

## Part 6 — Test it

### Quick API test (no UI, verifies token + channel + permissions in one shot)

```bash
curl -s -X POST http://localhost:8000/api/discord/send \
  -H 'Content-Type: application/json' \
  -d '{
    "bot_token": "YOUR_BOT_TOKEN",
    "channel_id": "YOUR_CHANNEL_ID",
    "applicant_name": "Sanatan Khemariya",
    "applicant_email": "you@example.com",
    "report": {
      "company_name": "Test Company",
      "website": "https://example.com",
      "summary": "Connectivity test.",
      "products_services": ["Testing"],
      "pain_points": ["None — this is a test"],
      "competitors": [{"name": "Rival Co", "website": "https://rival.example"}]
    }
  }'
```

✅ Success → `{"ok":true}` and a message appears in your channel: a gold embed with the applicant + company fields and `test-company-research-report.pdf` attached.

### Full end-to-end test (the real workflow)

1. Make sure the Discord config is saved in the sidebar.
2. Research any company, e.g. type `Figma` → **Research →**.
3. When the report card appears, watch the bottom row: **"Sending to Discord…"** → **"✓ Sent to Discord"**.
4. Open your Discord channel — the embed + PDF should be there, sent automatically with zero clicks.

---

## Troubleshooting

| Error in app | Meaning | Fix |
|---|---|---|
| `Discord bot token and channel ID are required` | Config not saved / empty | Fill both fields in the Discord tab, hit Save |
| `Discord API error 401: Invalid bot token` | Token wrong, has extra spaces, or was reset/revoked | Re-copy from Developer Portal → Bot → Reset Token |
| `Discord API error 403: The bot has no access to that channel…` | Bot not invited to that server, or missing permissions | Redo Part 3 — make sure all three permissions were checked and you authorized the right server; also check the channel isn't restricted (private channels need the bot explicitly added) |
| `Discord API error 404: Channel not found` | Wrong ID (often the Server ID by mistake) | Redo Part 4 — right-click the **channel**, Copy Channel ID |
| `Discord API error 429` | Rate limit (rare) | Wait a few seconds, retry |
| `"✓ Sent"` but nothing in Discord | You're looking at a different channel/server | Search the server for messages from the bot; verify the ID matches the channel you're viewing |
| Worked before, suddenly 401 | Token leaked to a public repo → Discord auto-revoked it | Reset Token, update config |

## What the evaluator will do

They'll paste **their** Bot Token + Channel ID into the same Discord tab (plus your name/email), run a research, and the report lands in **their** channel — no code changes needed. That's the whole point of the settings UI.
