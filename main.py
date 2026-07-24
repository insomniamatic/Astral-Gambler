import discord
from discord.ext import commands
import random
import json
from datetime import datetime, timedelta
from flask import Flask
import threading
import os

# Create bot with command prefix
bot = commands.Bot(command_prefix='Astra ', intents=discord.Intents.all())

# Create Flask app for pinging
app = Flask(__name__)

# Dictionary to store user balances (in memory - resets when bot restarts)
user_balances = {}
last_daily = {}

# Initialize user balance
def get_balance(user_id):
    if user_id not in user_balances:
        user_balances[user_id] = 500  # Starting balance
    return user_balances[user_id]

def set_balance(user_id, amount):
    user_balances[user_id] = amount

# Flask route for pinging
@app.route('/')
def home():
    return 'Bot is running! 🎰✨'

# Run Flask in background
def run_flask():
    app.run(host='0.0.0.0', port=8080)

# Event: Bot is ready
@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord! 🎰✨')
    await bot.change_presence(activity=discord.Game(name="Astra balance"))

# Command: balance - Check your money
@bot.command(name='balance')
async def balance(ctx):
    user_id = ctx.author.id
    balance = get_balance(user_id)
    embed = discord.Embed(title=f"💰 {ctx.author.name}'s Balance", description=f"You have **{balance}** ASTR coins!", color=discord.Color.gold())
    await ctx.send(embed=embed)

# Command: slots - Slot machine game
@bot.command(name='slots')
async def slots(ctx, bet: int):
    user_id = ctx.author.id
    balance = get_balance(user_id)
    
    if bet <= 0:
        await ctx.send("❌ Bet must be positive!")
        return
    
    if bet > balance:
        await ctx.send(f"❌ You don't have enough ASTR coins! You have {balance} ASTR coins.")
        return
    
    # Slot symbols
    symbols = ['🍎', '🍊', '🍋', '🍌', '🍉', '💎']
    result = [random.choice(symbols) for _ in range(3)]
    
    # Check if all match
    if result[0] == result[1] == result[2]:
        winnings = bet * 5  # 5x multiplier for jackpot
        new_balance = balance - bet + winnings
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎰 JACKPOT!", description=f"{result[0]} {result[1]} {result[2]}\n\n🎉 You won **{winnings}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.green())
        await ctx.send(embed=embed)
    elif result[0] == result[1] or result[1] == result[2]:
        winnings = bet * 2  # 2x multiplier for partial match
        new_balance = balance - bet + winnings
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎰 Two Match!", description=f"{result[0]} {result[1]} {result[2]}\n\n✨ You won **{winnings}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.blue())
        await ctx.send(embed=embed)
    else:
        new_balance = balance - bet
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎰 No Match", description=f"{result[0]} {result[1]} {result[2]}\n\n😔 You lost **{bet}** ASTR coins.\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.red())
        await ctx.send(embed=embed)

# Command: dice - Dice gambling
@bot.command(name='dice')
async def dice(ctx, bet: int, number: int = None):
    user_id = ctx.author.id
    balance = get_balance(user_id)
    
    if bet <= 0:
        await ctx.send("❌ Bet must be positive!")
        return
    
    if bet > balance:
        await ctx.send(f"❌ You don't have enough ASTR coins! You have {balance} ASTR coins.")
        return
    
    if number is None:
        await ctx.send("Usage: `Astra dice <bet> <number 1-6>`")
        return
    
    if number < 1 or number > 6:
        await ctx.send("❌ Number must be between 1-6!")
        return
    
    roll = random.randint(1, 6)
    
    if roll == number:
        winnings = bet * 6  # 6x multiplier
        new_balance = balance - bet + winnings
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎲 You Won!", description=f"You picked **{number}**, rolled **{roll}**\n\n🎉 You won **{winnings}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.green())
        await ctx.send(embed=embed)
    else:
        new_balance = balance - bet
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎲 You Lost", description=f"You picked **{number}**, rolled **{roll}**\n\n😔 You lost **{bet}** ASTR coins.\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.red())
        await ctx.send(embed=embed)

# Command: coinflip - Coin flip betting (defaults to heads)
@bot.command(name='coinflip')
async def coinflip(ctx, bet: int, choice: str = None):
    user_id = ctx.author.id
    balance = get_balance(user_id)
    
    if bet <= 0:
        await ctx.send("❌ Bet must be positive!")
        return
    
    if bet > balance:
        await ctx.send(f"❌ You don't have enough ASTR coins! You have {balance} ASTR coins.")
        return
    
    # Default to heads if no choice provided
    if choice is None:
        choice = 'heads'
    elif choice.lower() not in ['heads', 'tails', 'h', 't']:
        await ctx.send("Usage: `Astra coinflip <bet> [heads/tails]` (defaults to heads)")
        return
    else:
        choice = 'heads' if choice.lower() in ['heads', 'h'] else 'tails'
    
    flip = random.choice(['heads', 'tails'])
    
    if flip == choice:
        winnings = bet * 2  # 2x multiplier
        new_balance = balance - bet + winnings
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🪙 You Won!", description=f"You chose **{choice}**, coin landed on **{flip}**\n\n🎉 You won **{winnings}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.green())
        await ctx.send(embed=embed)
    else:
        new_balance = balance - bet
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🪙 You Lost", description=f"You chose **{choice}**, coin landed on **{flip}**\n\n😔 You lost **{bet}** ASTR coins.\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.red())
        await ctx.send(embed=embed)

# Command: roulette - Higher or Lower number game (defaults to higher)
@bot.command(name='roulette')
async def roulette(ctx, bet: int, guess: str = None):
    user_id = ctx.author.id
    balance = get_balance(user_id)
    
    if bet <= 0:
        await ctx.send("❌ Bet must be positive!")
        return
    
    if bet > balance:
        await ctx.send(f"❌ You don't have enough ASTR coins! You have {balance} ASTR coins.")
        return
    
    # Default to higher if no guess provided
    if guess is None:
        guess = 'higher'
    elif guess.lower() not in ['higher', 'lower', 'h', 'l']:
        await ctx.send("Usage: `Astra roulette <bet> [higher/lower]` (defaults to higher)")
        return
    else:
        guess = 'higher' if guess.lower() in ['higher', 'h'] else 'lower'
    
    number = random.randint(1, 100)
    target = random.randint(1, 100)
    
    if (guess == 'higher' and target > number) or (guess == 'lower' and target < number):
        winnings = bet * 3  # 3x multiplier
        new_balance = balance - bet + winnings
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎯 You Won!", description=f"Number was **{number}**, you guessed **{guess}**, target was **{target}**\n\n🎉 You won **{winnings}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.green())
        await ctx.send(embed=embed)
    else:
        new_balance = balance - bet
        set_balance(user_id, new_balance)
        embed = discord.Embed(title="🎯 You Lost", description=f"Number was **{number}**, you guessed **{guess}**, target was **{target}**\n\n😔 You lost **{bet}** ASTR coins.\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.red())
        await ctx.send(embed=embed)

# Command: daily - Get daily coins
@bot.command(name='daily')
async def daily(ctx):
    user_id = ctx.author.id
    now = datetime.now()
    
    if user_id in last_daily:
        next_daily = last_daily[user_id] + timedelta(hours=24)
        if now < next_daily:
            time_left = next_daily - now
            hours = time_left.seconds // 3600
            minutes = (time_left.seconds % 3600) // 60
            await ctx.send(f"⏳ Come back in **{hours}h {minutes}m** for your daily ASTR coins!")
            return
    
    daily_amount = 100
    balance = get_balance(user_id)
    new_balance = balance + daily_amount
    set_balance(user_id, new_balance)
    last_daily[user_id] = now
    
    embed = discord.Embed(title="💰 Daily Reward!", description=f"You got **{daily_amount}** ASTR coins!\nNew balance: **{new_balance}** ASTR coins", color=discord.Color.gold())
    await ctx.send(embed=embed)

# Command: leaderboard - Top winners
@bot.command(name='leaderboard')
async def leaderboard(ctx):
    if not user_balances:
        await ctx.send("No one has gambled yet!")
        return
    
    sorted_balances = sorted(user_balances.items(), key=lambda x: x[1], reverse=True)[:10]
    
    embed = discord.Embed(title="🏆 Leaderboard - ASTR Coins", color=discord.Color.gold())
    
    for idx, (user_id, balance) in enumerate(sorted_balances, 1):
        try:
            user = await bot.fetch_user(user_id)
            embed.add_field(name=f"#{idx} {user.name}", value=f"**{balance}** ASTR coins", inline=False)
        except:
            embed.add_field(name=f"#{idx} Unknown User", value=f"**{balance}** ASTR coins", inline=False)
    
    await ctx.send(embed=embed)

# Command: afk - Change name to AFK
@bot.command(name='afk')
async def afk(ctx):
    try:
        member = ctx.author
        new_name = f"afk({member.name})"
        await member.edit(nick=new_name)
        embed = discord.Embed(title="😴 AFK Mode Activated!", description=f"Your name has been changed to **{new_name}**", color=discord.Color.purple())
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to change your nickname!")
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")

# Command: help_gambler - Show all commands
@bot.command(name='help')
async def help_gambler(ctx):
    embed = discord.Embed(title="🎰 Astral Gambler Commands", color=discord.Color.purple())
    embed.add_field(name="Astra balance", value="Check your ASTR coin balance", inline=False)
    embed.add_field(name="Astra slots <bet>", value="Play slots machine (3x-5x payout)", inline=False)
    embed.add_field(name="Astra dice <bet> <1-6>", value="Guess the dice roll (6x payout)", inline=False)
    embed.add_field(name="Astra coinflip <bet> [heads/tails]", value="Flip a coin (2x payout) - defaults to heads", inline=False)
    embed.add_field(name="Astra roulette <bet> [higher/lower]", value="Guess if number is higher/lower (3x payout) - defaults to higher", inline=False)
    embed.add_field(name="Astra daily", value="Get 100 free ASTR coins (once per 24 hours)", inline=False)
    embed.add_field(name="Astra leaderboard", value="See top 10 richest players", inline=False)
    embed.add_field(name="Astra afk", value="Set your nickname to AFK status", inline=False)
    embed.set_footer(text="Start with 500 ASTR coins! ✨")
    await ctx.send(embed=embed)

# Start Flask in a separate thread
flask_thread = threading.Thread(target=run_flask, daemon=True)
flask_thread.start()

# Run the bot
bot.run(os.getenv('DISCORD_TOKEN'))
