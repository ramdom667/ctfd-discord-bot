import discord
import requests
import asyncio
import time
import json
from datetime import datetime

CTFD_URL = "http://149.202.151.12"
CTFD_API_TOKEN = "votre token ctfd"
DISCORD_BOT_TOKEN = "token bot discord"
DISCORD_CHANNEL_ID_NOTIFS = 0 #id chanel notification
DISCORD_CHANNEL_ID_CHALLENGES = 0 #id chanel challenge
POLL_INTERVAL_SECONDS = 15 #interval de verification

seen_notification_ids = set()
seen_challenge_ids = set()
NOTIFICATIONS_INITIALIZED = False
FIRST_RUN_CHALLENGES = True 

intents = discord.Intents.default()
client = discord.Client(intents=intents)

http = requests.Session()
http.headers.update({
    "Authorization": f"Token {CTFD_API_TOKEN}",
    "Content-Type": "application/json"
})

async def check_ctfd_notifications():
    global seen_notification_ids, NOTIFICATIONS_INITIALIZED
    channel = client.get_channel(DISCORD_CHANNEL_ID_NOTIFS)
    if not channel: return

    try:
        resp = http.get(f"{CTFD_URL}/api/v1/notifications")
        notifications = resp.json().get('data', [])

        if not NOTIFICATIONS_INITIALIZED:
            for notif in notifications: seen_notification_ids.add(notif['id'])
            NOTIFICATIONS_INITIALIZED = True
            return

        for notif in notifications:
            if notif['id'] not in seen_notification_ids:
                seen_notification_ids.add(notif['id'])
                try:
                    embed = discord.Embed(
                        title=f"🔔 Nouvelle Annonce : {notif['title']}",
                        description=notif['content'],
                        color=discord.Color.blue(),
                        timestamp=datetime.fromisoformat(notif['date'])
                    )
                    await channel.send(embed=embed)
                except: pass
    except: pass

async def check_ctfd_challenges():
    global seen_challenge_ids, FIRST_RUN_CHALLENGES
    channel = client.get_channel(DISCORD_CHANNEL_ID_CHALLENGES)
    if not channel: return

    try:
        resp_admin = http.get(f"{CTFD_URL}/api/v1/challenges?view=admin")
        admin_challenges = resp_admin.json().get('data', [])

        for chal in admin_challenges:
            chal_id = chal['id']
            chal_name = chal.get('name', 'Inconnu')

            if chal_id in seen_challenge_ids:
                continue

            try:
                details_resp = http.get(f"{CTFD_URL}/api/v1/challenges/{chal_id}")
                if details_resp.status_code != 200:
                    continue
                
                details = details_resp.json().get('data', {})
                state = str(details.get('state', '')).lower()

                if state == 'hidden':
                    continue

                req_resp = http.get(f"{CTFD_URL}/api/v1/challenges/{chal_id}/requirements")
                req_data = req_resp.json().get('data', {})
                
                is_locked = False
                prereq_ids = req_data.get('prerequisites', []) if req_data else []

                if prereq_ids:
                    for pid in prereq_ids:
                        parent_resp = http.get(f"{CTFD_URL}/api/v1/challenges/{pid}")
                        parent_data = parent_resp.json().get('data', {})
                        parent_solves = parent_data.get('solves', 0)
                        
                        if parent_solves == 0:
                            is_locked = True
                            break
                
                if is_locked:
                    continue

            except:
                continue

            seen_challenge_ids.add(chal_id)

            if FIRST_RUN_CHALLENGES:
                continue

            try:
                embed = discord.Embed(
                    title=f"💥 Nouveau Challenge : {chal_name}",
                    color=discord.Color.red()
                )
                embed.add_field(name="Catégorie", value=chal.get('category', 'Inconnue'), inline=True)
                embed.add_field(name="Points", value=str(chal.get('value', 'Inconnus')), inline=True)
                await channel.send(embed=embed)
            except: pass

        if FIRST_RUN_CHALLENGES:
            FIRST_RUN_CHALLENGES = False

    except: pass

async def polling_loop():
    while not client.is_closed():
        await check_ctfd_notifications()
        await check_ctfd_challenges()
        await asyncio.sleep(POLL_INTERVAL_SECONDS)

@client.event
async def on_ready():
    print(f'Connecté en tant que {client.user}')
    client.loop.create_task(polling_loop())

client.run(DISCORD_BOT_TOKEN)
