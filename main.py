import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

objetos_reciclaje = {
    "botella de vidrio": "Contenedor BLANCO (Limpia y sin tapa).",
    "frasco de vidrio": "Contenedor BLANCO.",
    "papel": "Contenedor BLANCO (Seco y sin grasa).",
    "carton": "Contenedor BLANCO (Desarmado).",
    "latas": "Contenedor BLANCO (Aluminio).",
    "botella de plastico": "Contenedor BLANCO (Aplastada).",
    "restos de comida": "Contenedor VERDE (Orgánicos).",
    "cascaras de fruta": "Contenedor VERDE.",
    "servilletas usadas": "Contenedor NEGRO.",
    "papel higienico": "Contenedor NEGRO.",
    "tapabocas": "Contenedor NEGRO.",
    "carton con grasa": "Contenedor NEGRO."
}

@bot.event
async def on_ready():
    print(f'✅ Bot conectado con éxito como {bot.user}')

@bot.command()
async def ayuda(ctx):
    guia = (
        "♻️ **GUÍA DE USO — Bot de Reciclaje**\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "👋 ¡Hola! Soy tu asistente de reciclaje. Te ayudo a saber en qué contenedor va cada residuo.\n\n"
        "📌 **COMANDOS DISPONIBLES**\n\n"
        "🔹 `!ayuda`\n"
        "   Muestra esta guía de uso.\n\n"
        "🔹 `!lista`\n"
        "   Muestra todos los objetos que tengo registrados.\n\n"
        "🔹 `!reciclar [objeto]`\n"
        "   Consulta en qué contenedor tirar un objeto.\n"
        "   📝 Ejemplo: `!reciclar papel`\n\n"
        "🔹 `!anadir`\n"
        "   Añade un nuevo objeto al listado de reciclaje.\n"
        "   ⏱️ Tienes 30 segundos para responder cada pregunta.\n\n"
        "🔹 `!eliminar`\n"
        "   Elimina un objeto del listado con confirmación previa.\n"
        "   ⏱️ Tienes 30 segundos para responder cada pregunta.\n\n"
        "🔹 `!editar`\n"
        "   Cambia la clasificación de un objeto ya existente.\n"
        "   ⏱️ Tienes 30 segundos para responder cada pregunta.\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "🗑️ **CONTENEDORES DISPONIBLES**\n\n"
        "⬜ **BLANCO** — Vidrio y reciclables limpios (papel, cartón, latas, plástico)\n"
        "🟩 **VERDE** — Orgánicos (restos de comida, cáscaras)\n"
        "⬛ **NEGRO** — Residuos no reciclables (servilletas, papel higiénico, mascarillas)\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "💡 **CONSEJO:** Si no sabes el nombre exacto del objeto, usa `!lista` primero."
    )
    await ctx.send(guia)

@bot.command()
async def lista(ctx):
    nombres = ", ".join(objetos_reciclaje.keys())
    mensaje = (
        "📋 **Objetos disponibles para consultar:**\n"
        f"_{nombres}_\n\n"
        "✍️ Escribe `!reciclar` seguido de uno de estos nombres."
    )
    await ctx.send(mensaje)

@bot.command()
async def reciclar(ctx, *, objeto: str):
    objeto_query = objeto.lower().strip()
    if objeto_query in objetos_reciclaje:
        await ctx.send(f'♻️ **"{objeto}"** va en el **{objetos_reciclaje[objeto_query]}**')
    else:
        await ctx.send(f'❌ No reconozco "{objeto}". Prueba escribiendo `!lista` para ver los nombres exactos.')

@bot.command()
async def eliminar(ctx):
    def es_del_mismo_usuario(m):
        return m.author == ctx.author and m.channel == ctx.channel

    await ctx.send("🗑️ **Eliminar objeto**\n¿Qué objeto quieres eliminar?")
    try:
        msg_objeto = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        objeto = msg_objeto.content.lower().strip()

        if objeto not in objetos_reciclaje:
            await ctx.send(f'❌ No encontré **"{objeto}"** en el listado. Usa `!lista` para ver los nombres exactos.')
            return

        await ctx.send(
            f'⚠️ ¿Seguro que quieres eliminar **"{objeto}"** ({objetos_reciclaje[objeto]})?\n'
            "Escribe **sí** para confirmar o **no** para cancelar."
        )
        msg_confirmacion = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        respuesta = msg_confirmacion.content.lower().strip()

        if respuesta in ("sí", "si", "s"):
            del objetos_reciclaje[objeto]
            await ctx.send(f'✅ El objeto **"{objeto}"** ha sido eliminado del listado.')
        else:
            await ctx.send("↩️ Eliminación cancelada. El objeto sigue en el listado.")

    except Exception:
        await ctx.send("⏱️ Se acabó el tiempo. Escribe `!eliminar` para intentarlo de nuevo.")

@bot.command()
async def editar(ctx):
    def es_del_mismo_usuario(m):
        return m.author == ctx.author and m.channel == ctx.channel

    await ctx.send("✏️ **Editar objeto**\n¿Qué objeto quieres editar?")
    try:
        msg_objeto = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        objeto = msg_objeto.content.lower().strip()

        if objeto not in objetos_reciclaje:
            await ctx.send(f'❌ No encontré **"{objeto}"** en el listado. Usa `!lista` para ver los nombres exactos.')
            return

        clasificacion_actual = objetos_reciclaje[objeto]
        await ctx.send(
            f'📋 Clasificación actual de **"{objeto}"**: {clasificacion_actual}\n\n'
            "¿Cuál será la nueva clasificación?"
        )
        msg_nueva = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        nueva_clasificacion = msg_nueva.content.strip()

        if not nueva_clasificacion:
            await ctx.send("❌ No escribiste ninguna clasificación. Intenta de nuevo con `!editar`.")
            return

        objetos_reciclaje[objeto] = nueva_clasificacion
        await ctx.send(
            f'✅ ¡Actualizado con éxito!\n'
            f'♻️ **"{objeto}"**\n'
            f'   Antes: ~~{clasificacion_actual}~~\n'
            f'   Ahora: **{nueva_clasificacion}**'
        )

    except Exception:
        await ctx.send("⏱️ Se acabó el tiempo. Escribe `!editar` para intentarlo de nuevo.")

@bot.command()
async def anadir(ctx):
    def es_del_mismo_usuario(m):
        return m.author == ctx.author and m.channel == ctx.channel

    await ctx.send("➕ **Añadir nuevo objeto**\n¿Cómo se llama el objeto que quieres añadir?")
    try:
        msg_objeto = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        objeto = msg_objeto.content.lower().strip()

        if not objeto:
            await ctx.send("❌ No escribiste ningún nombre. Intenta de nuevo con `!anadir`.")
            return

        if objeto in objetos_reciclaje:
            await ctx.send(f'⚠️ El objeto **"{objeto}"** ya existe con la clasificación: **{objetos_reciclaje[objeto]}**')
            return

        await ctx.send(f'✏️ Entendido: **"{objeto}"**\n¿En qué contenedor o clasificación va? (Ejemplo: Contenedor VERDE)')
        msg_clasificacion = await bot.wait_for('message', timeout=30.0, check=es_del_mismo_usuario)
        clasificacion = msg_clasificacion.content.strip()

        if not clasificacion:
            await ctx.send("❌ No escribiste ninguna clasificación. Intenta de nuevo con `!anadir`.")
            return

        objetos_reciclaje[objeto] = clasificacion
        await ctx.send(
            f'✅ ¡Añadido con éxito!\n'
            f'♻️ **"{objeto}"** → **{clasificacion}**\n'
            f'Ahora puedes usar `!reciclar {objeto}` para consultarlo.'
        )

    except Exception:
        await ctx.send("⏱️ Se acabó el tiempo. Escribe `!anadir` para intentarlo de nuevo.")

bot.run("")