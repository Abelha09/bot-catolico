import discord
from discord.ext import commands, tasks
import requests
import random
import datetime
from bs4 import BeautifulSoup

TOKEN = "SEU_TOKEN_AQUI"
CANAL_VERSICULO = 123456789012345678  # substitua pelo ID do canal

bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())

# ================== Funções Auxiliares ==================

# Lista básica de livros da Bíblia com número aproximado de capítulos
# (para sorteio aleatório — pode ser refinado depois com dados exatos)
livros = {
    "Gn": 50, "Ex": 40, "Sl": 150, "Pr": 31, "Is": 66,
    "Mt": 28, "Mc": 16, "Lc": 24, "Jo": 21, "At": 28,
    "Rm": 16, "1Cor": 16, "2Cor": 13, "Ef": 6, "Fl": 4,
    "Cl": 4, "Hb": 13, "Ap": 22
}

# Busca versículo na BibleAPI (Ave-Maria)
def buscar_versiculo(ref):
    url = f"https://bibleapi.co/api/verses/ave-maria/{ref}"
    r = requests.get(url)
    if r.status_code == 200:
        data = r.json()
        livro = data['book']['name']
        capitulo = data['chapter']
        numero = data['number']
        texto = data['text']
        return f"📖 {livro} {capitulo},{numero}\n\n{texto}"
    else:
        return "❌ Não encontrei esse versículo na tradução Ave-Maria."

# Gera referência aleatória no estilo católico
def referencia_aleatoria():
    livro = random.choice(list(livros.keys()))
    capitulo = random.randint(1, livros[livro])
    versiculo = random.randint(1, 20)  # assume máx. 20 versículos por capítulo (simples)
    return f"{livro} {capitulo},{versiculo}"

# Pega frases de santos via scraping (A12)
def frase_santo():
    url = "https://www.a12.com/frases-de-santos"
    r = requests.get(url)
    if r.status_code != 200:
        return "❌ Não consegui acessar as frases de santos."

    soup = BeautifulSoup(r.text, "html.parser")
    frases = [f.text.strip() for f in soup.select(".frase")]

    if frases:
        return random.choice(frases)
    else:
        return "❌ Não encontrei frases de santos no site."

# Orações católicas
oracoes = {
    "pai-nosso": "Pai nosso que estais nos céus, santificado seja o vosso nome...\nAmém.",
    "ave-maria": "Ave Maria, cheia de graça, o Senhor é convosco...\nAmém.",
    "creio": "Creio em Deus Pai Todo-Poderoso, Criador do céu e da terra...\nAmém."
}

# ================== Eventos ==================

@bot.event
async def on_ready():
    print(f"✅ Bot {bot.user} está online!")
    versiculo_diario.start()

# ================== Comandos ==================

@bot.command()
async def versiculo(ctx, referencia: str):
    """Uso: !versiculo Jo 15,6"""
    resposta = buscar_versiculo(referencia)
    await ctx.send(resposta)

@bot.command()
async def oracao(ctx, nome: str):
    """Uso: !oracao pai-nosso"""
    nome = nome.lower()
    if nome in oracoes:
        await ctx.send(f"🙏 {oracoes[nome]}")
    else:
        await ctx.send("❌ Oração não encontrada. Tente: pai-nosso, ave-maria, creio.")

@bot.command()
async def santo(ctx):
    """Uso: !santo"""
    await ctx.send(f"✨ {frase_santo()}")

# ================== Versículo + Santo do Dia ==================

@tasks.loop(hours=24)
async def versiculo_diario():
    canal = bot.get_channel(CANAL_VERSICULO)
    if canal:
        hoje = datetime.date.today().strftime("%d/%m/%Y")

        # gera uma referência aleatória
        ref = referencia_aleatoria()
        texto = buscar_versiculo(ref)
        frase = frase_santo()

        mensagem = (
            f"📅 **Versículo e Frase do Dia** ({hoje})\n\n"
            f"{texto}\n\n"
            f"✨ {frase}"
        )

        await canal.send(mensagem)

@versiculo_diario.before_loop
async def before():
    await bot.wait_until_ready()

# ===============================================================
bot.run(TOKEN)
