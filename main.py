import flet as ft
import json
import urllib.request
from pathlib import Path

# PEGA AQUÍ TU API KEY DE GROQ (entre las comillas)
API_KEY = "gsk_..."

MEM_FILE = Path("memoria_etern.json")

def cargar_memoria():
    if MEM_FILE.exists():
        return json.loads(MEM_FILE.read_text(encoding="utf-8"))
    return {"hechos": {}}

def guardar_memoria(mem):
    MEM_FILE.write_text(json.dumps(mem, ensure_ascii=False, indent=2), encoding="utf-8")

def consultar_ia_real(mensaje, mem):
    if API_KEY == "gsk_TU_CLAVE_AQUI" or not API_KEY:
        return "⚠️ Falta configurar tu API Key de Groq."

    recuerdos = ", ".join([f"{k}: {v}" for k, v in mem["hechos"].items()])
    instruccion = f"Eres Etern, una IA directa y útil en Android. Responde en español. Datos guardados: [{recuerdos}]."

    partes_url = ["https:", "", "https://groq.com", "openai", "v1", "chat", "completions"]
    url = "/".join(partes_url)

    headers = {
        "Authorization": f"Bearer {API_KEY.strip()}",
        "Content-Type": "application/json",
        "User-Agent": "EternAI/1.0"
    }
    datos = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": instruccion},
            {"role": "user", "content": mensaje}
        ]
    }
    try:
        req = urllib.request.Request(url, data=json.dumps(datos).encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            return res["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"Error de conexión: {str(e)}"

def responder(texto, mem):
    t = texto.strip()
    if t.lower().startswith("aprende ") and "=" in t[8:]:
        k, v = [x.strip() for x in t[8:].split("=", 1)]
        mem["hechos"][k.lower()] = v
        guardar_memoria(mem)
        return f"Memoria actualizada: {k} = {v}."
    return consultar_ia_real(t, mem)

def main(page: ft.Page):
    page.title = "Etern AI"
    page.bgcolor = "#000000"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 15

    mem = cargar_memoria()

    header = ft.Container(
        content=ft.Row(
            [
                ft.Text("ETERN", size=22, weight=ft.FontWeight.BOLD, color="#ffffff"),
                ft.Text("AI", size=22, weight=ft.FontWeight.BOLD, color="#8a2be2"),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(bottom=10, top=10),
    )

    chat = ft.ListView(expand=True, spacing=12, auto_scroll=True)

    def agregar_mensaje(texto, es_usuario=False):
        burbuja = ft.Container(
            content=ft.Column(
                [
                    ft.Text("TÚ" if es_usuario else "ETERN", size=10, weight=ft.FontWeight.BOLD, color="#aaaaaa" if es_usuario else "#9d4edd"),
                    ft.Text(texto, size=15, color="#ffffff", selectable=True),
                ],
                spacing=3,
            ),
            bgcolor="#1c1c1e" if es_usuario else "#0f0f11",
            border=None if es_usuario else ft.border.all(1, "#222222"),
            border_radius=15,
            padding=12,
        )
        chat.controls.append(
            ft.Row(
                [burbuja],
                alignment=ft.MainAxisAlignment.END if es_usuario else ft.MainAxisAlignment.START,
            )
        )

    agregar_mensaje("Sistema en línea. Soy Etern. Pregúntame lo que sea o usa 'aprende tema = dato'.", es_usuario=False)

    input_msg = ft.TextField(
        hint_text="Pregúntale algo a Etern...",
        bgcolor="#141414",
        border_color="#2c2c2e",
        focused_border_color="#8a2be2",
        border_radius=25,
        expand=True,
        color="#ffffff",
    )

    def enviar_click(e):
        if not input_msg.value.strip():
            return
        texto_usuario = input_msg.value
        input_msg.value = ""
        agregar_mensaje(texto_usuario, es_usuario=True)
        page.update()

        respuesta_ia = responder(texto_usuario, mem)
        agregar_mensaje(respuesta_ia, es_usuario=False)
        page.update()

    input_msg.on_submit = enviar_click

    btn_enviar = ft.IconButton(
        icon=ft.Icons.SEND_ROUNDED,
        bgcolor="#8a2be2",
        icon_color="#ffffff",
        on_click=enviar_click,
    )

    page.add(
        header,
        ft.Divider(height=1, color="#1f1f1f"),
        chat,
        ft.Row([input_msg, btn_enviar], spacing=8),
    )

ft.app(target=main)
