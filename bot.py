import discord
from discord.ext import commands
import pandas as pd
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from datetime import datetime

# -----------------------------
# CONFIGURATION DU BOT
# -----------------------------
import os
TOKEN = os.getenv("TOKEN")
CHANNEL_ID = 1534204656509653152
EXCEL_FILE = "Almanax_Dofus_Calendrier_Complet_2.xlsx"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.command()
async def test(ctx):
    await ctx.send("Le bot fonctionne ! 🚀")
    
@bot.command()
async def almanax(ctx):
    """Envoie l'Almanax du jour immédiatement."""
    await daily_task()
# -----------------------------
# FONCTION : LIRE LE FICHIER EXCEL
# -----------------------------
def get_today_almanax():
    df = pd.read_excel(EXCEL_FILE)

    # Date du jour en France
    paris_tz = pytz.timezone("Europe/Paris")
    today = datetime.now(paris_tz)
    jour = today.day
    mois = today.strftime("%B")  # Mois en anglais → on convertit ensuite

    # Conversion des mois anglais → français
    mois_fr = {
        "January": "Janvier",
        "February": "Février",
        "March": "Mars",
        "April": "Avril",
        "May": "Mai",
        "June": "Juin",
        "July": "Juillet",
        "August": "Août",
        "September": "Septembre",
        "October": "Octobre",
        "November": "Novembre",
        "December": "Décembre"
    }
    mois = mois_fr[mois]

    # Filtrer la ligne du jour
    row = df[(df["Jour"] == jour) & (df["Mois"] == mois)]

    if row.empty:
        return None

    row = row.iloc[0]

    # Extraction des données
    offrande = row["Offrande"]
    kamas = row["Kamas"]
    categorie = str(row["Catégorie"]) if "Catégorie" in row else ""
    description = row["Description"]

    # Construction du message
    message = f"📅 **Almanax – {jour} {mois}**\n"
    message += f"🎁 **Offrande :** {offrande}\n"
    message += f"💰 **Kamas :** {kamas}\n"

    # Catégorie optionnelle
    if categorie.strip() != "" and categorie.lower() != "nan":
        message += f"🏷️ **Catégorie :** {categorie}\n"

    message += f"✨ **Bonus du jour :**\n{description}"

    return message

# -----------------------------
# TÂCHE QUOTIDIENNE À 00H01
# -----------------------------
async def daily_task():
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        print("Salon introuvable.")
        return

    message = get_today_almanax()
    if message:
        await channel.send(message)
    else:
        await channel.send("⚠️ Impossible de trouver les données Almanax pour aujourd'hui.")

# -----------------------------
# SCHEDULER (créé une seule fois)
# -----------------------------
paris_tz = pytz.timezone("Europe/Paris")
scheduler = AsyncIOScheduler(timezone=paris_tz)

@bot.event
async def on_ready():
    print(f"Bot connecté en tant que {bot.user}")

    # Empêche de recréer le scheduler à chaque reconnexion
    if not scheduler.running:
        scheduler.add_job(
            daily_task,
            CronTrigger(hour=0, minute=1, timezone=paris_tz)
        )
        scheduler.start()
        print("Scheduler démarré !")

# -----------------------------
# LANCEMENT DU BOT
# -----------------------------
bot.run(TOKEN)
