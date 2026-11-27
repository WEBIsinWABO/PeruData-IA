import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def consultar_mcp(departamento):
    carpeta = Path(__file__).parent

    parametros = StdioServerParameters(
        command=sys.executable,
        args=[str(carpeta / "servidor.py")],
        cwd=str(carpeta)
    )

    async with stdio_client(parametros) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()

            resultado = await sesion.call_tool(
                "consultar_alumnos",
                {"departamento": departamento}
            )

            return resultado