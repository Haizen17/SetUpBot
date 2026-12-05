import os
import random
import sqlite3
from typing import Optional
import discord
from discord import app_commands
from discord.ext import commands
from model import get_class  # Asegúrate de que tu archivo se llame model.py

TOKEN = "TU_TOKEN_AQUI"


class SetupBot(commands.Bot):

  def __init__(self):
    intents = discord.Intents.default()
    super().__init__(command_prefix="!", intents=intents)

  async def setup_hook(self):
    await self.tree.sync()
    print("Comandos Slash sincronizados.")


bot = SetupBot()

# --- BASE DE DATOS SQLITE ---
conn = sqlite3.connect("rankings.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS puntajes (
        guild_id INTEGER,
        user_id INTEGER,
        user_name TEXT,
        categoria TEXT,
        puntaje INTEGER,
        PRIMARY KEY (guild_id, user_id)
    )
""")
conn.commit()


# --- LÓGICA DE PUNTUACIÓN DEL 1 AL 100 ---
def calcular_puntaje(categoria: str, confianza: float) -> int:
  if categoria == "Caos":
    # Si es Caos, a mayor seguridad del modelo, menor nota (entre 5 y 40 puntos)
    return max(1, int((1 - confianza) * 35) + 5)
  else:
    # Para Minimalista, RGB y Cozy: escala entre 55 y 100 puntos
    return min(100, int(55 + (confianza * 45)))


# --- BANCO DE CONSEJOS SEGÚN CATEGORÍA Y PUNTAJE ---
def obtener_consejo(categoria: str, puntaje: int) -> str:
  consejos = {
      "Caos": [
          (
              "Usa precintos (bridas) o velcro para juntar todos los cables que"
              " cuelgan detrás del escritorio en un solo haz."
          ),
          (
              "Pega la zapatilla eléctrica (alargue) por debajo de la tabla del"
              " escritorio con cinta doble faz resistente para despejar el"
              " suelo."
          ),
          (
              "Haz una limpieza rápida de la superficie: deja solo teclado,"
              " mouse y monitor, y saca vasos, papeles o cajas."
          ),
          (
              "Una canaleta de cables bajo la mesa cuesta muy poco y oculta el"
              " 80% del desorden visual al instante."
          ),
      ],
      "Minimalista_bajo": [
          (
              "Para subir de nivel minimalista, intenta cambiar el mouse o"
              " teclado a versiones inalámbricas para eliminar cables sobre la"
              " mesa."
          ),
          (
              "Un brazo articulado para el monitor libera muchísimo espacio"
              " visual en el escritorio y le da un aspecto más limpio."
          ),
          (
              "Reduce los objetos decorativos a 1 o 2 piezas clave para evitar"
              " que el escritorio se vea saturado."
          ),
      ],
      "Minimalista_alto": [
          (
              "¡Gran orden! Una barra de luz (ScreenBar) sobre el monitor"
              " mejorará tu iluminación sin ocupar espacio en la mesa."
          ),
          (
              "Mantén una paleta de máximo 2 o 3 colores neutros (blanco,"
              " negro, gris o madera) para conservar esa estética impecable."
          ),
          (
              "Prueba colocar una base de carga inalámbrica oculta o discreta"
              " para evitar cables sueltos cuando cargues el celular."
          ),
      ],
      "RGB_bajo": [
          (
              "Evita dejar todas las luces en modo 'arcoíris' aleatorio: elige"
              " una combinación de 2 colores (ej. violeta y azul) para que se"
              " vea más pro."
          ),
          (
              "Oculta las tiras LED detrás del borde del escritorio o del"
              " monitor; la luz indirecta se ve mucho mejor que ver los LED"
              " directos."
          ),
          (
              "Sincroniza el fondo de pantalla con el color principal de tus"
              " periféricos para darle cohesión visual al setup."
          ),
      ],
      "RGB_alto": [
          (
              "¡Nivel gamer top! Puedes sumar difusores de luz o paneles"
              " geométricos en la pared para equilibrar la iluminación del"
              " cuarto."
          ),
          (
              "Usa software como SignalRGB o OpenRGB para sincronizar los"
              " efectos de teclado, mouse y gabinete al mismo ritmo."
          ),
          (
              "Apaga la luz principal de la habitación y deja solo la"
              " iluminación ambiental del setup para lograr contraste máximo."
          ),
      ],
      "Cozy_bajo": [
          (
              "Cambia las luces blancas frías por lámparas o tiras de luz"
              " cálida (tono ámbar/amarillo) para lograr ese ambiente acogedor."
          ),
          (
              "Agrega una planta pequeña (natural o artificial) en una esquina"
              " del escritorio para darle vida y contraste orgánico."
          ),
          (
              "Un mousepad XL de fieltro o tela en tonos cálidos (marrón, beige"
              " o verde oscuro) transforma al instante la textura de la mesa."
          ),
      ],
      "Cozy_alto": [
          (
              "¡Ambiente súper acogedor! Una lámpara de mesa con luz tenue o"
              " velas LED completan la atmósfera perfecta para sesiones largas."
          ),
          (
              "Combina accesorios de madera (como un reposamuñecas o soporte de"
              " auriculares) para reforzar esa estética cálida."
          ),
          (
              "Un fondo de pantalla con paisajes naturales o tonos cálidos"
              " terminará de integrar el monitor con el resto de tu"
              " decoración."
          ),
      ],
  }

  if categoria == "Caos":
    lista = consejos["Caos"]
  else:
    clave = f"{categoria}_alto" if puntaje >= 80 else f"{categoria}_bajo"
    lista = consejos.get(clave, consejos["Caos"])

  return random.choice(lista)


@bot.event
async def on_ready():
  print(f"Bot conectado como {bot.user}")


# --- COMANDO 1: /analizar ---
@bot.tree.command(
    name="analizar",
    description="Analiza la foto de tu setup, lo categoriza y le da puntaje",
)
@app_commands.describe(imagen="Sube la foto de tu setup (.png, .jpg, .webp)")
async def analizar(interaction: discord.Interaction, imagen: discord.Attachment):
  if not imagen.filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
    await interaction.response.send_message(
        "Por favor, sube un archivo de imagen válido (.png, .jpg, .jpeg,"
        " .webp).",
        ephemeral=True,
    )
    return

  await interaction.response.defer()

  unique_filename = f"{interaction.id}_{imagen.filename}"
  image_path = f"./{unique_filename}"
  await imagen.save(image_path)

  try:
    clase_limpia, confianza = get_class(image_path=image_path)
    puntaje = calcular_puntaje(clase_limpia, confianza)
    porcentaje = round(confianza * 100, 1)
    consejo = obtener_consejo(clase_limpia, puntaje)

    # Guardar en la base de datos si supera el récord anterior del usuario
    cursor.execute(
        """
            INSERT INTO puntajes (guild_id, user_id, user_name, categoria, puntaje)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET
                categoria = excluded.categoria,
                puntaje = excluded.puntaje,
                user_name = excluded.user_name
            WHERE excluded.puntaje > puntajes.puntaje
        """,
        (
            interaction.guild.id,
            interaction.user.id,
            interaction.user.display_name,
            clase_limpia,
            puntaje,
        ),
    )
    conn.commit()

    colores = {
        "Minimalista": discord.Color.light_grey(),
        "RGB": discord.Color.purple(),
        "Cozy": discord.Color.orange(),
        "Caos": discord.Color.red(),
    }

    embed = discord.Embed(
        title="🔍 Análisis de Setup Completado",
        color=colores.get(clase_limpia, discord.Color.blurple()),
    )
    embed.add_field(name="Categoría", value=f"**{clase_limpia}**", inline=True)
    embed.add_field(
        name="Puntuación", value=f"**{puntaje} / 100**", inline=True
    )
    embed.add_field(
        name="Seguridad IA", value=f"{porcentaje}%", inline=True
    )
    embed.add_field(
        name="💡 Consejo para mejorar", value=consejo, inline=False
    )
    embed.set_image(url=imagen.url)
    embed.set_footer(text=f"Setup de {interaction.user.display_name}")

    await interaction.followup.send(embed=embed)

  finally:
    if os.path.exists(image_path):
      os.remove(image_path)


# --- COMANDO 2: /ranking (CON FILTRO POR TUS 4 CATEGORÍAS) ---
@bot.tree.command(
    name="ranking",
    description="Muestra el Top 10 de setups (general o por categoría)",
)
@app_commands.describe(categoria="Filtra por una categoría específica")
@app_commands.choices(
    categoria=[
        app_commands.Choice(name="Minimalista", value="Minimalista"),
        app_commands.Choice(name="RGB", value="RGB"),
        app_commands.Choice(name="Cozy", value="Cozy"),
        app_commands.Choice(name="Caos", value="Caos"),
    ]
)
async def ranking(
    interaction: discord.Interaction,
    categoria: Optional[app_commands.Choice[str]] = None,
):
  if categoria:
    cursor.execute(
        """
            SELECT user_name, categoria, puntaje FROM puntajes 
            WHERE guild_id = ? AND categoria = ? 
            ORDER BY puntaje DESC LIMIT 10
        """,
        (interaction.guild.id, categoria.value),
    )
    titulo = f"🏆 Top Setups: {categoria.value}"
  else:
    cursor.execute(
        """
            SELECT user_name, categoria, puntaje FROM puntajes 
            WHERE guild_id = ? 
            ORDER BY puntaje DESC LIMIT 10
        """,
        (interaction.guild.id,),
    )
    titulo = f"🏆 Top General — {interaction.guild.name}"

  filas = cursor.fetchall()

  if not filas:
    await interaction.response.send_message(
        "No hay setups registrados en esta categoría todavía. Usa `/analizar`.",
        ephemeral=True,
    )
    return

    descripcion = ""
    for i, (nombre, cat, pts) in enumerate(filas, start=1):
        medalla = (
            "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"#{i}"
        )
        if categoria:
            descripcion += f"{medalla} **{nombre}** — **{pts} pts**\n"
        else:
            descripcion += f"{medalla} **{nombre}** — **{pts} pts** (*{cat}*)\n"

    embed = discord.Embed(
        title=titulo, description=descripcion, color=discord.Color.gold()
    )
    await interaction.response.send_message(embed=embed)


# --- COMANDO 3: /comparar ---
@bot.tree.command(
    name="comparar", description="Compara tu setup contra el de otro usuario"
)
@app_commands.describe(rival="El miembro del servidor con quien quieres comparar")
async def comparar(interaction: discord.Interaction, rival: discord.Member):
    cursor.execute(
        "SELECT categoria, puntaje FROM puntajes WHERE guild_id = ? AND user_id = ?",
        (interaction.guild.id, interaction.user.id),
    )
    datos_user = cursor.fetchone()

    cursor.execute(
        "SELECT categoria, puntaje FROM puntajes WHERE guild_id = ? AND user_id = ?",
        (interaction.guild.id, rival.id),
    )
    datos_rival = cursor.fetchone()

    if not datos_user or not datos_rival:
        await interaction.response.send_message(
            "Ambos usuarios deben haber analizado su setup con `/analizar` primero.",
            ephemeral=True,
        )
        return

    cat1, pts1 = datos_user
    cat2, pts2 = datos_rival

    if pts1 > pts2:
        resultado = f"👑 Gana **{interaction.user.display_name}** por **{pts1 - pts2} puntos**"
    elif pts2 > pts1:
        resultado = f"👑 Gana **{rival.display_name}** por **{pts2 - pts1} puntos**"
    else:
        resultado = "🤝 **¡Empate técnico!**"

    embed = discord.Embed(
        title="⚔️ Duelo de Setups",
        description=resultado,
        color=discord.Color.green(),
    )
    embed.add_field(
        name=interaction.user.display_name,
        value=f"**{pts1} pts**\n({cat1})",
        inline=True,
    )
    embed.add_field(
        name=rival.display_name, value=f"**{pts2} pts**\n({cat2})", inline=True
    )
    await interaction.response.send_message(embed=embed)


bot.run(TOKEN)
