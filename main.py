#!/usr/bin/env python3

# ==========================================================
# Sistema Anti-Roubo para Notebook Linux
#
# Funcionalidades:
# - Monitora desconexão do carregador
# - Dispara alarme sonoro
# - Interface gráfica
# - Ativação/desativação
#
# Autor: Você :)
# ==========================================================

import tkinter as tk
from tkinter import messagebox
import subprocess
import threading
import time
import pygame

# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

# Caminho do som do alarme
ALARM_SOUND = "alarm.mp3"

# Dispositivo AC detectado pelo upower
POWER_DEVICE = "/org/freedesktop/UPower/devices/line_power_AC"

# Senha para desativar
PASSWORD = "1234"

# ==========================================================
# VARIÁVEIS GLOBAIS
# ==========================================================

monitoring = False
alarm_triggered = False

# ==========================================================
# INICIALIZAÇÃO DO SOM
# ==========================================================

pygame.mixer.init()

# ==========================================================
# FUNÇÃO: verifica se carregador está conectado
# ==========================================================

def charger_connected():
    """
    Consulta o upower para descobrir
    se a fonte está conectada.

    Retorna:
        True  -> conectado
        False -> desconectado
    """

    try:
        output = subprocess.check_output(
            ["upower", "-i", POWER_DEVICE],
            text=True
        )

        for line in output.splitlines():
            if "online:" in line:
                return "yes" in line.lower()

    except Exception as e:
        print("Erro ao verificar energia:", e)

    return False

# ==========================================================
# FUNÇÃO: tocar alarme
# ==========================================================

def play_alarm():
    """
    Toca o alarme continuamente
    até o programa ser desligado.
    """

    global alarm_triggered

    pygame.mixer.music.load(ALARM_SOUND)

    # loop = -1 -> infinito
    pygame.mixer.music.play(-1)

    alarm_triggered = True

# ==========================================================
# FUNÇÃO: parar alarme
# ==========================================================

def stop_alarm():
    """
    Interrompe o som do alarme.
    """

    global alarm_triggered

    pygame.mixer.music.stop()

    alarm_triggered = False

# ==========================================================
# THREAD DE MONITORAMENTO
# ==========================================================

def monitor_power():

    global monitoring

    previous_state = charger_connected()

    while monitoring:

        current_state = charger_connected()

        # Detecta remoção da fonte
        if previous_state and not current_state:

            status_label.config(
                text="ALERTA: Fonte desconectada!",
                fg="red"
            )

            play_alarm()

            messagebox.showwarning(
                "ALERTA",
                "Carregador desconectado!"
            )

        previous_state = current_state

        time.sleep(1)

# ==========================================================
# ATIVAR MONITORAMENTO
# ==========================================================

def activate_system():

    global monitoring

    if monitoring:
        return

    monitoring = True

    status_label.config(
        text="Sistema ativado",
        fg="green"
    )

    # Thread separada para não travar GUI
    thread = threading.Thread(
        target=monitor_power,
        daemon=True
    )

    thread.start()

# ==========================================================
# DESATIVAR SISTEMA
# ==========================================================

def deactivate_system():

    global monitoring

    password = password_entry.get()

    if password != PASSWORD:
        messagebox.showerror(
            "Erro",
            "Senha incorreta!"
        )
        return

    monitoring = False

    stop_alarm()

    status_label.config(
        text="Sistema desativado",
        fg="black"
    )

# ==========================================================
# INTERFACE GRÁFICA
# ==========================================================

root = tk.Tk()

root.title("Sistema Anti-Roubo")

root.geometry("400x250")

# Texto principal
title_label = tk.Label(
    root,
    text="Sistema Anti-Roubo",
    font=("Arial", 18, "bold")
)

title_label.pack(pady=10)

# Status atual
status_label = tk.Label(
    root,
    text="Sistema desativado",
    font=("Arial", 14)
)

status_label.pack(pady=10)

# Campo senha
password_label = tk.Label(
    root,
    text="Senha:"
)

password_label.pack()

password_entry = tk.Entry(
    root,
    show="*"
)

password_entry.pack(pady=5)

# Botão ativar
activate_button = tk.Button(
    root,
    text="Ativar",
    bg="green",
    fg="white",
    width=20,
    command=activate_system
)

activate_button.pack(pady=10)

# Botão desativar
deactivate_button = tk.Button(
    root,
    text="Desativar",
    bg="red",
    fg="white",
    width=20,
    command=deactivate_system
)

deactivate_button.pack(pady=10)

# Inicia interface
root.mainloop()