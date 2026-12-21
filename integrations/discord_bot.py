"""Discord adapter for ShadowcraftAI API.

Required environment variables:
  DISCORD_TOKEN
  SHADOWCRAFTAI_API_KEY

Optional:
  SHADOWCRAFTAI_URL (defaults to the deployed ShadowcraftAI service)
"""
import os
import re

import discord
import httpx

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
AI_URL = os.getenv(
    "SHADOWCRAFTAI_URL",
    "https://shadowcraftai-api.onrender.com",
).rstrip("/")
AI_KEY = os.getenv("SHADOWCRAFTAI_API_KEY", "").strip()

if not DISCORD_TOKEN:
    raise RuntimeError("Missing DISCORD_TOKEN environment variable.")
if not AI_KEY:
    raise RuntimeError("Missing SHADOWCRAFTAI_API_KEY environment variable.")

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"ShadowcraftAI Discord connected as {client.user}")


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    mentioned = client.user is not None and client.user in message.mentions
    has_prefix = message.content.startswith("!shadow ")
    if not mentioned and not has_prefix:
        return

    prompt = message.content
    if client.user is not None:
        prompt = re.sub(rf"<@!?{client.user.id}>", "", prompt)
    if has_prefix:
        prompt = prompt[len("!shadow "):]
    prompt = prompt.strip()

    if not prompt:
        await message.reply("Napisz, o co chcesz zapytać.")
        return

    guild_id = message.guild.id if message.guild else "dm"
    session_id = f"discord-{guild_id}-{message.author.id}"
    headers = {"Authorization": f"Bearer {AI_KEY}"}

    try:
        async with httpx.AsyncClient(timeout=60) as http:
            response = await http.post(
                f"{AI_URL}/chat",
                json={"message": prompt, "session_id": session_id},
                headers=headers,
            )
            response.raise_for_status()
            answer = response.json().get("answer", "API nie zwróciło odpowiedzi.")

        # Discord messages have a 2000-character limit.
        for start in range(0, len(answer), 1900):
            await message.reply(answer[start:start + 1900])
    except httpx.HTTPStatusError as exc:
        print(f"ShadowcraftAI API returned HTTP {exc.response.status_code}: {exc}")
        await message.reply("ShadowcraftAI API odrzuciło zapytanie. Sprawdź klucz API.")
    except httpx.HTTPError as exc:
        print(f"Could not reach ShadowcraftAI API: {exc}")
        await message.reply("Nie mogę teraz połączyć się z ShadowcraftAI API.")
    except Exception as exc:
        print(f"Unexpected Discord adapter error: {exc}")
        await message.reply("Wystąpił błąd podczas obsługi wiadomości.")


client.run(DISCORD_TOKEN)
