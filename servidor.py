import pandas as pd
from pathlib import Path
from mcp.server import MCPServer

mcp = MCPServer("Datos Publicos Peru")

carpeta = Path(__file__).parent
archivo = next(carpeta.glob("IIEE*.csv"))

df = pd.read_csv(
    archivo,
    encoding="utf-8-sig",
    sep=None,
    engine="python"
)

@mcp.tool()
def consultar_departamento(departamento: str) -> dict:
    """Consulta datos educativos de un departamento del Peru."""

    resultado = df[df["dpto"] == departamento.strip().upper()]

    return {
        "departamento": departamento.upper(),
        "registros": len(resultado),
        "alumnos_extranjeros": int(resultado["alu_ext"].sum()),
        "fuente": "MINEDU - Datos Abiertos Peru, 2024"
    }

@mcp.tool()
def consultar_alumnos(departamento: str) -> dict:
    """Consulta la cantidad de alumnos de un departamento."""

    resultado = df[df["dpto"] == departamento.strip().upper()]

    if resultado.empty:
        return {
            "departamento": departamento.strip().upper(),
            "mensaje": "No se encontraron datos para el departamento solicitado."
        }

    return {
        "departamento": departamento.upper(),
        "total_alumnos": int(resultado["total_alu"].sum()),
        "alumnos_extranjeros": int(resultado["alu_ext"].sum()),
        "fuente": "MINEDU - Datos Abiertos Peru, 2024"
    }
if __name__ == "__main__":
    mcp.run() 