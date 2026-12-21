"""Minimal Discord adapter. Install discord.py separately (requirements-discord.txt)."""
import os
import discord
import httpx

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
AI_URL = os.getenv("SHADOWCRAFTAI_URL", "https://shadowcraftai-api.onrender.com").rstrip("/")
AI_KEY = os.getenv("SHADOWCRAFTAI_API_KEY")
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"ShadowcraftAI Discord connected as {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return
    if client.user not in message.mentions and not message.content.startswith("!shadow "):
        return
    prompt = message.content.replace(f"<@{client.user.id}>", "").strip()
    if prompt.startswith("!shadow "):
        prompt = prompt[len("!shadow "):].strip()
    if not prompt:
        await message.reply("Napisz, o co chcesz zapytać.")
        return
    session_id = f"discord-{message.guild.id if message.guild else 'dm'}-{message.author.id}"
    headers = {"Authorization": f"Bearer {AI_KEY}"}
    try:
        async with httpx.AsyncClient(timeout=35) as http:
            response = await http.post(
                f"{AI_URL}/chat",
                json={"message": prompt, "session_id": session_id},
                headers=headers,
            )
            response.raise_for_status()
            answer = response.json()["answer"]
        # Discord messages have a 2000-character limit.
        for start in range(0, len(answer), 1900):
            await message.reply(answer[start:start + 1900])
    except Exception:
        await message.reply("Nie mogę teraz połączyć się z ShadowcraftAI API.")


if not DISCORD_TOKEN:
    raise RuntimeError("Ustaw zmienną środowiskową DISCORD_TOKEN.")
client.run(DISCORD_TOKEN)
