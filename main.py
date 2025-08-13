import os, io, discord
from discord.ext import commands
from discord import app_commands

# Variables de entorno
TOKEN = os.getenv("TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
GUILD_ID = int(os.getenv("GUILD_ID", "0"))  # ID de tu servidor para sincronizar slash commands

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    guild = discord.Object(id=GUILD_ID)
    try:
        await bot.tree.sync(guild=guild)
        print("Slash commands sincronizados en el servidor ✅")
    except Exception as e:
        print(f"Error al sincronizar comandos: {e}")

# Slash command: enviar archivos
@bot.tree.command(name="enviar", description="Enviar foto o video al canal elegido")
@app_commands.describe(archivo="Adjunta tu archivo", canal="Canal destino")
async def enviar(interaction: discord.Interaction, archivo: discord.Attachment, canal: discord.TextChannel):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ No autorizado.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)  # evita timeout
    data = await archivo.read()

    try:
        await canal.send(file=discord.File(fp=io.BytesIO(data), filename=archivo.filename))
    except discord.Forbidden:
        await interaction.followup.send("❌ No tengo permisos para enviar archivos en ese canal.", ephemeral=True)
        return
    except discord.HTTPException as e:
        await interaction.followup.send(f"❌ Error al enviar archivo: {e}", ephemeral=True)
        return

    await interaction.followup.send("✅ Enviado correctamente.", ephemeral=True)

# Comando por DM: !send <channel_id>
@bot.command(name="send")
async def send(ctx, canal_id: int):
    if ctx.author.id != OWNER_ID:
        return
    if ctx.guild is not None:
        await ctx.reply("Úsalo por DM conmigo.", delete_after=10)
        return
    if not ctx.message.attachments:
        await ctx.send("Adjunta al menos un archivo al mensaje.")
        return

    try:
        canal = await bot.fetch_channel(canal_id)
    except discord.NotFound:
        await ctx.send("❌ Canal no encontrado.")
        return
    except discord.Forbidden:
        await ctx.send("❌ No tengo permisos para acceder a ese canal.")
        return

    for adj in ctx.message.attachments:
        data = await adj.read()
        await canal.send(file=discord.File(fp=io.BytesIO(data), filename=adj.filename))

    await ctx.send("✅ Enviado correctamente.")

bot.run(TOKEN)
