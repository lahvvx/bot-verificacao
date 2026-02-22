import discord
from discord.ext import commands
import datetime
import json

import os
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

CONFIG_FILE = "config.json"

def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_config(data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)

config = load_config()

# =========================
# ANTI ALT (conta nova)
# =========================

@bot.event
async def on_member_join(member):
    dias = (datetime.datetime.utcnow() - member.created_at).days

    if dias < 3:
        await member.kick(reason="Conta muito nova (Anti-Alt)")
        print(f"{member} removido por conta nova.")

# =========================
# BOTÃO DE VERIFICAÇÃO
# =========================

class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verificar", style=discord.ButtonStyle.green)
    async def verificar(self, interaction: discord.Interaction, button: discord.ui.Button):

        guild_id = str(interaction.guild.id)

        if guild_id not in config:
            return await interaction.response.send_message(
                "Sistema não configurado.",
                ephemeral=True
            )

        role_id = config[guild_id]["role"]
        log_id = config[guild_id].get("logs")

        role = interaction.guild.get_role(role_id)

        if role:
            await interaction.user.add_roles(role)

        await interaction.response.send_message(
            "✅ Você foi verificado!",
            ephemeral=True
        )

        if log_id:
            canal_logs = interaction.guild.get_channel(log_id)

            if canal_logs:
                embed = discord.Embed(
                    title="Novo usuário verificado",
                    color=discord.Color.green(),
                    timestamp=datetime.datetime.utcnow()
                )

                embed.set_thumbnail(url=interaction.user.display_avatar.url)
                embed.add_field(name="Usuário", value=interaction.user.mention)
                embed.add_field(name="ID", value=interaction.user.id)
                embed.add_field(name="Conta criada", value=interaction.user.created_at.strftime("%d/%m/%Y"))

                await canal_logs.send(embed=embed)

# =========================
# COMANDO /logs
# =========================

@bot.tree.command(name="logs", description="Definir canal de logs")
@commands.has_permissions(administrator=True)
async def logs(interaction: discord.Interaction, canal: discord.TextChannel):

    guild_id = str(interaction.guild.id)

    if guild_id not in config:
        config[guild_id] = {}

    config[guild_id]["logs"] = canal.id
    save_config(config)

    await interaction.response.send_message(
        "Canal de logs definido!",
        ephemeral=True
    )

# =========================
# COMANDO /verificacao
# =========================

@bot.tree.command(name="verificacao", description="Configurar sistema de verificação")
@commands.has_permissions(administrator=True)
async def verificacao(interaction: discord.Interaction, canal: discord.TextChannel, cargo: discord.Role):

    guild_id = str(interaction.guild.id)

    if guild_id not in config:
        config[guild_id] = {}

    config[guild_id]["role"] = cargo.id
    config[guild_id]["channel"] = canal.id

    save_config(config)

    embed = discord.Embed(
        title="Verificação",
        description="Clique no botão abaixo para se verificar.",
        color=discord.Color.blue()
    )

    await canal.send(embed=embed, view=VerifyView())

    await interaction.response.send_message(
        "Sistema configurado!",
        ephemeral=True
    )

# =========================
# READY
# =========================

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot online como {bot.user}")

bot.run(TOKEN)