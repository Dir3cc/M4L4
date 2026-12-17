import discord
from discord.ext import commands
from logic import DB_Manager

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)
DATABASE = "example.db"
manager = DB_Manager(DATABASE)


def fmt(value, default="Bilinmiyor"):
    if value is None or str(value).strip() == "":
        return default
    return str(value).strip()


def fmt_pct(value):
    if value is None or str(value).strip() == "":
        return "Bilinmiyor"
    try:
        num = float(value)
        # Veritabanında 0.38 veya 38.0 şeklinde tutulmuş olabilir
        pct = num * 100 if 0 <= num <= 1 else num
        return f"%{pct:.1f}"
    except ValueError:
        return str(value).strip()


@bot.event
async def on_ready():
    print(f'{bot.user.name} botu çalışmaya hazır!')


@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name='ortak')
    if channel:
        await channel.send(f'Sunucuya hoş geldin, {member.mention}!')


@bot.command()
async def ping(ctx):
    await ctx.send('Pong!')


@bot.command()
async def hello(ctx):
    await ctx.send(f'Merhaba, {ctx.author.mention}!')


@bot.command()
async def echo(ctx, *, message: str):
    await ctx.send(message)


@bot.command(name='fighter', aliases=['ufc', 'dovuscu'])
async def fighter_cmd(ctx, *, fighter_name: str):
    rows = manager.search_fighters(fighter_name, limit=5)

    if not rows:
        await ctx.send(f"**{fighter_name}** adına kayıtlı bir UFC dövüşçüsü bulunamadı.")
        return

    # Tam eşleşme varsa onu seç, yoksa ilk eşleşeni al
    selected = rows[0]
    for row in rows:
        if row[1].lower() == fighter_name.strip().lower():
            selected = row
            break

    (
        fighter_id, name, dob, height_cm, weight_lbs, reach_cm, stance,
        wins, losses, draws, slpm, str_acc, sapm, str_def,
        td_avg, td_acc, td_def, sub_avg, url
    ) = selected

    embed = discord.Embed(
        title=f"🥊 {fmt(name)}",
        description=f"**ID:** `{fmt(fighter_id)}` | **Stil:** {fmt(stance)}",
        color=discord.Color.red()
    )

    record = f"{fmt(wins, '0')}G - {fmt(losses, '0')}M - {fmt(draws, '0')}B"
    embed.add_field(name="📊 Kayıt (G-M-B)", value=record, inline=True)
    embed.add_field(name="📅 Doğum Tarihi", value=fmt(dob), inline=True)
    embed.add_field(name="📏 Boy / Kilo / Uzanma", value=f"{fmt(height_cm)} cm / {fmt(weight_lbs)} lbs / {fmt(reach_cm)} cm", inline=False)

    striking = (
        f"**SLpM:** {fmt(slpm, '0.0')} | **SAcM:** {fmt(sapm, '0.0')}\n"
        f"**İsabet:** {fmt_pct(str_acc)} | **Savunma:** {fmt_pct(str_def)}"
    )
    grappling = (
        f"**TD Ort.:** {fmt(td_avg, '0.0')} | **Sub Ort.:** {fmt(sub_avg, '0.0')}\n"
        f"**TD İsabet:** {fmt_pct(td_acc)} | **TD Savunma:** {fmt_pct(td_def)}"
    )
    embed.add_field(name="👊 Vuruş (Striking)", value=striking, inline=True)
    embed.add_field(name="🤼 Güreş / Submission", value=grappling, inline=True)

    if url and str(url).strip():
        embed.add_field(name="🔗 Profil", value=f"[UFCStats Sayfası]({str(url).strip()})", inline=False)

    if len(rows) > 1:
        others = ", ".join(r[1] for r in rows if r != selected)[:200]
        if others:
            embed.set_footer(text=f"Diğer eşleşmeler: {others}")

    await ctx.send(embed=embed)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send('Lütfen gerekli tüm argümanları sağlayın (örnek: `!fighter Charles Oliveira`).')
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send('Komut bulunamadı!')
    else:
        await ctx.send('Komut çalıştırılırken bir hata oluştu.')


TOKEN = "..."
bot.run(TOKEN)