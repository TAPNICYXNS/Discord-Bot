import os, io, discord
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user} (id: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Slash commands sincronizados: {len(synced)}")
    except Exception as e:
        print(f"Error al sincronizar comandos: {e}")

# Slash command: enviar foto/video a un canal
@bot.tree.command(name="enviar", description="El bot publica tu foto/video en el canal elegido")
@app_commands.describe(archivo="Adjunta la foto o video", canal="Canal destino")
async def enviar(interaction: discord.Interaction, archivo: discord.Attachment, canal: discord.TextChannel):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ No autorizado.", ephemeral=True)
        return

    # Evita timeout de Discord
    await interaction.response.defer(ephemeral=True)
    
    # Leer archivo
    data = await archivo.read()
    
    # Enviar al canal
    await canal.send(file=discord.File(fp=io.BytesIO(data), filename=archivo.filename))
    
    # Confirmación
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
    canal = bot.get_channel(canal_id)
    if canal is None:
        await ctx.send("❌ No encontré ese canal. ¿Está el bot en el servidor?")
        return
    for adj in ctx.message.attachments:
        data = await adj.read()
        await canal.send(file=discord.File(fp=io.BytesIO(data), filename=adj.filename))
    await ctx.send("✅ Enviado correctamente.")

bot.run(TOKEN)
