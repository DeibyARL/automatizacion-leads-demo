import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

CSV_PATH = Path("leads.csv")
SUMMARY_PATH = Path("resumen_diario.md")

def clasificar_lead(mensaje: str) -> tuple[str, str]:
    msg = mensaje.lower()
    if any(k in msg for k in ["urgente", "caido", "hack", "error", "hoy"]):
        prioridad = "Alta"
    elif any(k in msg for k in ["precio", "cotizacion", "presupuesto", "auditoria"]):
        prioridad = "Media"
    else:
        prioridad = "Normal"

    if any(k in msg for k in ["seguridad", "ssl", "firewall", "hack"]):
        area = "Seguridad"
    else:
        area = "Automatizacion"
    return prioridad, area

def cargar_existentes() -> set[tuple[str, str]]:
    if not CSV_PATH.exists():
        return set()
    with CSV_PATH.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return {(row["contacto"], row["mensaje"]) for row in reader}

def procesar_lead(nombre: str, contacto: str, mensaje: str, vistos: set[tuple[str, str]]) -> str:
    clave = (contacto, mensaje)
    if clave in vistos:
        return f"[DUPLICADO OMITIDO] {nombre} ({contacto}) ya estaba registrado."

    prioridad, area = clasificar_lead(mensaje)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")

    nuevo_archivo = not CSV_PATH.exists()
    with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if nuevo_archivo:
            writer.writerow(["fecha", "nombre", "contacto", "area", "prioridad", "mensaje"])
        writer.writerow([fecha, nombre, contacto, area, prioridad, mensaje])

    vistos.add(clave)
    return (
        f"Hola {nombre}, recibimos tu mensaje sobre {area} "
        f"(prioridad {prioridad}). Un especialista te respondera pronto "
        f"por {contacto} con los siguientes pasos."
    )

def generar_resumen_md() -> None:
    if not CSV_PATH.exists():
        return
    with CSV_PATH.open("r", newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))

    por_area = Counter(r["area"] for r in filas)
    por_prio = Counter(r["prioridad"] for r in filas)
    altas = [r for r in filas if r["prioridad"] == "Alta"]

    lineas = [
        "# Resumen Diario de Prospectos",
        "",
        f"- **Total registrados:** {len(filas)}",
        f"- **Por área:** " + ", ".join(f"{k}: {v}" for k, v in por_area.items()),
        f"- **Por prioridad:** " + ", ".join(f"{k}: {v}" for k, v in por_prio.items()),
        "",
        "## Prioridad Alta",
    ]
    if altas:
        for r in altas:
            lineas.append(f"- {r['fecha']} — {r['nombre']} ({r['contacto']}): {r['mensaje']}")
    else:
        lineas.append("- Sin casos urgentes pendientes.")

    SUMMARY_PATH.write_text("\n".join(lineas) + "\n", encoding="utf-8")

if __name__ == "__main__":
    vistos = cargar_existentes()
    pruebas = [
        ("Clinica Norte", "+58-414-0000000", "Necesito cotizacion para automatizar citas por WhatsApp"),
        ("Taller Sur", "taller@ejemplo.com", "Urgente: tenemos un error en el formulario y sospechamos de un hack"),
    ]
    for nombre, contacto, msg in pruebas:
        print("REPLY:", procesar_lead(nombre, contacto, msg, vistos))

    generar_resumen_md()
    print("\nResumen generado en resumen_diario.md:")
    print(SUMMARY_PATH.read_text(encoding="utf-8"))
