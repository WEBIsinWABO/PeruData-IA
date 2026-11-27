
import asyncio
import json
import sys
from pathlib import Path
import streamlit as st
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


carpeta = Path(__file__).parent



cliente = Groq(api_key=st.secrets["GROQ_API_KEY"])


async def preguntar_ia(pregunta):
    parametros = StdioServerParameters(
        command=sys.executable,
        args=[str(carpeta / "servidor.py")],
        cwd=str(carpeta)
    )

    async with stdio_client(parametros) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()

            herramientas = []

            for herramienta in (await sesion.list_tools()).tools:
                herramientas.append({
                    "type": "function",
                    "function": {
                        "name": herramienta.name,
                        "description": herramienta.description or "",
                        "parameters": herramienta.input_schema
                    }
                })

            mensajes = [
                {
                    "role": "system",
                    "content": (
                        "Eres PerúData IA, un asistente de datos educativos "
                        "peruanos. Responde en español de forma clara. "
                        "Para obtener cifras del MINEDU, utiliza las "
                        "herramientas MCP. Nunca inventes cantidades. "
                        "Los datos disponibles pertenecen al dataset de 2024. "
                        "Si no encuentras información, indícalo."
                    )
                },
                {
                    "role": "user",
                    "content": pregunta
                }
            ]

            respuesta = cliente.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=mensajes,
                tools=herramientas,
                tool_choice="auto",
                reasoning_effort="low",
                max_completion_tokens=1200
            )

            mensaje = respuesta.choices[0].message

            if not mensaje.tool_calls:
                return mensaje.content or "No se obtuvo una respuesta."

            llamadas = []

            for llamada in mensaje.tool_calls:
                llamadas.append({
                    "id": llamada.id,
                    "type": "function",
                    "function": {
                        "name": llamada.function.name,
                        "arguments": llamada.function.arguments
                    }
                })

            mensajes.append({
                "role": "assistant",
                "content": mensaje.content,
                "tool_calls": llamadas
            })

            for llamada in mensaje.tool_calls:
                argumentos = json.loads(llamada.function.arguments)

                resultado = await sesion.call_tool(
                    llamada.function.name,
                    argumentos
                )

                datos = resultado.structured_content

                if datos is None:
                    datos = [
                        bloque.text
                        for bloque in resultado.content
                        if bloque.type == "text"
                    ]

                mensajes.append({
                    "role": "tool",
                    "tool_call_id": llamada.id,
                    "content": json.dumps({
                        "error": resultado.is_error,
                        "datos": datos
                    }, ensure_ascii=False)
                })

            respuesta_final = cliente.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=mensajes,
                reasoning_effort="low",
                max_completion_tokens=1200
            )

            return (
                respuesta_final.choices[0].message.content
                or "No se pudo generar la respuesta final."
            )


if __name__ == "__main__":
    pregunta = "¿Cuántos alumnos extranjeros hay en Piura?"
    print(asyncio.run(preguntar_ia(pregunta)))
