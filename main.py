import discord
from discord.ext import commands, tasks
from datetime import datetime, timedelta
import os

# Create bot with command prefix
bot = commands.Bot(command_prefix='Astr ', intents=discord.Intents.all())

# Dictionary to store AFK users and their start time
afk_users = {}  # {user_id: start_datetime}
afk_expiry = {}  # {user_id: expiry_datetime}

# Event: Bot is ready
@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord! 😴✨')
    await bot.change_presence(activity=discord.Game(name="Astr afk"))
    check_afk_expiry.start()  # Start the expiry checker

# Helper function to format time offline
def format_time_offline(start_time):
    """Format the time someone has been offline"""
    time_diff = datetime.now() - start_time
    
    # Calculate months and days
    months = time_diff.days // 30
    days = time_diff.days % 30
    hours = time_diff.seconds // 3600
    minutes = (time_diff.seconds % 3600) // 60
    seconds = time_diff.seconds % 60
    
    if months > 0:
        return f"{months}m {days}d {hours}h"
    elif days > 0:
        return f"{days}d {hours}h {minutes}m"
    elif hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"

# Helper function to format time remaining
def format_time_remaining(expiry_time):
    """Format the time until AFK expires"""
    time_left = expiry_time - datetime.now()
    
    months = time_left.days // 30
    days = time_left.days % 30
    hours = time_left.seconds // 3600
    minutes = (time_left.seconds % 3600) // 60
    
    if months > 0:
        return f"{months}m {days}d {hours}h"
    elif days > 0:
        return f"{days}d {hours}h {minutes}m"
    else:
        return f"{hours}h {minutes}m"

# Command: afk - Set AFK status
@bot.command(name='afk')
async def afk(ctx):
    user_id = ctx.author.id
    start_time = datetime.now()
    expiry_time = datetime.now() + timedelta(days=150)  # 5 months = ~150 days
    
    afk_users[user_id] = start_time
    afk_expiry[user_id] = expiry_time
    
    embed = discord.Embed(
        title="😴 AFK Mode Activated!",
        description=f"You are now AFK\n\nSend any message to remove AFK status!",
        color=discord.Color.purple()
    )
    await ctx.send(embed=embed)

# Event: Check mentions
@bot.event
async def on_message(message):
    # Ignore bot messages
    if message.author.bot:
        await bot.process_commands(message)
        return
    
    # Check if message contains mentions
    if message.mentions:
        for mentioned_user in message.mentions:
            if mentioned_user.id in afk_users:
                expiry = afk_expiry.get(mentioned_user.id)
                # Check if AFK hasn't expired
                if expiry and datetime.now() < expiry:
                    start_time = afk_users[mentioned_user.id]
                    time_offline = format_time_offline(start_time)
                    
                    embed = discord.Embed(
                        title="😴 User is AFK",
                        description=f"**{mentioned_user.name}** is currently offline\n\nOffline for: **{time_offline}**",
                        color=discord.Color.orange()
                    )
                    await message.reply(embed=embed)
                else:
                    # AFK expired, remove them
                    if mentioned_user.id in afk_users:
                        del afk_users[mentioned_user.id]
                    if mentioned_user.id in afk_expiry:
                        del afk_expiry[mentioned_user.id]
    
    # Check if the sender is AFK (and sends a message to remove AFK)
    if message.author.id in afk_users:
        expiry = afk_expiry.get(message.author.id)
        if expiry and datetime.now() < expiry:
            # User sent a message while AFK, remove AFK status
            del afk_users[message.author.id]
            del afk_expiry[message.author.id]
            embed = discord.Embed(
                title="✅ Welcome Back!",
                description=f"Your AFK status has been removed!",
                color=discord.Color.green()
            )
            await message.reply(embed=embed)
    
    await bot.process_commands(message)

# Background task: Check and remove expired AFK users
@tasks.loop(hours=1)
async def check_afk_expiry():
    expired_users = []
    for user_id, expiry_time in afk_expiry.items():
        if datetime.now() > expiry_time:
            expired_users.append(user_id)
    
    for user_id in expired_users:
        if user_id in afk_users:
            del afk_users[user_id]
        del afk_expiry[user_id]
    
    if expired_users:
        print(f"Removed {len(expired_users)} expired AFK users")

# Command: afkstatus - Check who's AFK
@bot.command(name='afkstatus')
async def afk_status(ctx):
    if not afk_users:
        await ctx.send("No one is AFK right now!")
        return
    
    embed = discord.Embed(title="😴 AFK Status", color=discord.Color.purple())
    
    for user_id, start_time in afk_users.items():
        try:
            user = await bot.fetch_user(user_id)
            time_offline = format_time_offline(start_time)
            expiry = afk_expiry.get(user_id)
            
            if expiry:
                time_remaining = format_time_remaining(expiry)
                embed.add_field(
                    name=f"{user.name}",
                    value=f"Offline for: **{time_offline}**\nExpires in: **{time_remaining}**",
                    inline=False
                )
            else:
                embed.add_field(name=f"{user.name}", value=f"Offline for: **{time_offline}**", inline=False)
        except:
            pass
    
    await ctx.send(embed=embed)

# Run the bot
bot.run(os.getenv('DISCORD_TOKEN'))
