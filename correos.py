#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Generador Correos Temporales - GAAJLOBO - Versión Mail.tm (Python)
# Optimizado para Termux por Zapia

import os
import sys
import json
import time
import subprocess
import platform
import random
import string
from datetime import datetime

# Intentar importar requests, si no, dar instrucciones claras
try:
    import requests
except ImportError:
    print("\033[91m❌ Falta la librería 'requests'.\033[0m")
    print("\033[93mInstálala ejecutando este comando en Termux:\033[0m")
    print("\n   pip install requests\n")
    sys.exit(1)

# Colores ANSI
VERDE = '\033[38;5;46m'
VERDE_OSCURO = '\033[38;5;22m'
TEXTO = '\033[38;5;250m'
ROJO = '\033[38;5;196m'
AZUL = '\033[38;5;39m'
AMARILLO = '\033[38;5;226m'
CYAN = '\033[38;5;51m'
RESET = '\033[0m'

# Variables globales
correo_actual = ""
password_actual = ""
token_actual = ""
dominios = []
HISTORIAL_FILE = os.path.expanduser("~/.tempmail_historial.txt")

def limpiar():
    os.system('cls' if platform.system() == 'Windows' else 'clear')
    print(f"{VERDE}")
    print(' ____  _   _   ____    ____    _     ____  _     ___  ____   ___  ')
    print('| __ )| | | | / ___|  / ___|  / \\   / ___|| |   / _ \\| __ ) / _ \\ ')
    print('|  _ \\| |_| || |  _  | |  _  / _ \\ | |  _ | |  | | | |  _ \\| | | |')
    print('| |_) |  _  || |_| | | |_| |/ ___ \\| |_| || |__| |_| | |_) | |_| |')
    print('|____/ |_| |_| \\____|  \\____/_/   \\_\\\\____||_____\\___/|____/ \\___/ ')
    print(f"\n{VERDE}           ✉️  GENERADOR CORREOS TEMPORALES  ✉️ {RESET}")
    print(f"{VERDE}                  * BY GAAJLOBO * (Mail.tm){RESET}\n")

def obtener_dominios():
    global dominios
    print(f"{AZUL}🔄 Obteniendo dominios disponibles...{RESET}")
    try:
        resp = requests.get("https://api.mail.tm/domains", timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            dominios = [item['domain'] for item in data.get('hydra:member', [])]
        else:
            raise Exception("Error en API")
    except:
        print(f"{ROJO}⚠️ No se pudieron obtener dominios. Usando lista de respaldo.{RESET}")
        dominios = ["mail.tm", "dcctal.com", "letterprotect.net"]
    
    if not dominios:
        dominios = ["mail.tm", "dcctal.com", "letterprotect.net"]

def generar_aleatorio(longitud=10):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=longitud))

def generar_password(longitud=12):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=longitud))

def copiar_portapapeles(texto):
    try:
        if platform.system() == 'Android' or 'TERMUX' in os.environ:
            process = subprocess.Popen(['termux-clipboard-set'], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            process.communicate(input=texto.encode())
            if process.returncode == 0:
                print(f"\n{VERDE}✅ Correo copiado al portapapeles!{RESET}")
            else:
                print(f"\n{AMARILLO}ℹ️ No se pudo copiar automáticamente (¿Instalaste Termux:API?){RESET}")
        else:
            print(f"\n{AMARILLO}ℹ️ Copia manualmente: {texto}{RESET}")
    except:
        pass

def guardar_historial(email):
    with open(HISTORIAL_FILE, 'a', encoding='utf-8') as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {email}\n")

def ver_historial():
    limpiar()
    print(f"{AZUL}📜 HISTORIAL DE CORREOS GENERADOS{RESET}")
    print(f"{AZUL}---------------------------------------------------{RESET}")
    try:
        if not os.path.exists(HISTORIAL_FILE):
             print(f"{VERDE_OSCURO}📭 No hay correos en el historial{RESET}")
             return
        with open(HISTORIAL_FILE, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
        if not lineas:
            print(f"{VERDE_OSCURO}📭 No hay correos en el historial{RESET}")
            return
        print(f"{TEXTO}Total de correos guardados: {VERDE}{len(lineas)}{RESET}\n")
        for linea in lineas[-20:]:
            print(f"{CYAN}{linea.strip()}{RESET}")
        print(f"\n{AZUL}---------------------------------------------------{RESET}")
        print(f"{AMARILLO}Mostrando los últimos 20 correos{RESET}")
    except Exception as e:
        print(f"{ROJO}❌ Error al leer historial: {e}{RESET}")

def limpiar_historial():
    try:
        open(HISTORIAL_FILE, 'w').close()
        print(f"{VERDE}✅ Historial limpiado correctamente{RESET}")
    except:
        print(f"{AMARILLO}ℹ️ El historial ya está vacío{RESET}")

def crear_cuenta_mail_tm(usuario, dominio, passwd):
    global correo_actual, password_actual, token_actual
    address = f"{usuario}@{dominio}"
    payload = {"address": address, "password": passwd}
    try:
        resp = requests.post("https://api.mail.tm/accounts", json=payload, timeout=10)
        if resp.status_code not in (200, 201):
            return False
        resp2 = requests.post("https://api.mail.tm/token", json=payload, timeout=10)
        if resp2.status_code == 200:
            data = resp2.json()
            token = data.get('token')
            if token:
                correo_actual = address
                password_actual = passwd
                token_actual = token
                return True
    except:
        pass
    return False

def ver_correos_recibidos():
    global token_actual, correo_actual
    if not correo_actual or not token_actual:
        print(f"\n{ROJO}⚠️ Primero genera un correo temporal{RESET}")
        return

    while True:
        limpiar()
        print(f"{AZUL}🔍 Bandeja de entrada: {VERDE}{correo_actual}{RESET}")
        print(f"{AZUL}---------------------------------------------------{RESET}")
        print(f"{AMARILLO}⏳ Consultando...{RESET}")
        print(f"{TEXTO}Escribe {ROJO}q{TEXTO} para volver o {ROJO}Enter{TEXTO} para refrescar{RESET}\n")

        try:
            headers = {"Authorization": f"Bearer {token_actual}"}
            resp = requests.get("https://api.mail.tm/messages", headers=headers, timeout=12)
            if resp.status_code != 200:
                print(f"{ROJO}❌ Error de conexión con la API{RESET}")
            else:
                data = resp.json()
                cantidad = data.get('hydra:totalItems', 0)
                mensajes = data.get('hydra:member', [])
                
                if cantidad == 0:
                    print(f"{VERDE_OSCURO}📭 No hay correos recibidos todavía{RESET}")
                else:
                    print(f"{VERDE}📩 {cantidad} correo(s) encontrado(s):{RESET}\n")
                    for idx, msg in enumerate(mensajes, 1):
                        remitente = msg.get('from', {}).get('address', 'Desconocido')
                        asunto = msg.get('subject', 'Sin asunto')
                        print(f"{VERDE}[{idx}]{RESET} De: {remitente}")
                        print(f"    Asunto: {asunto}")
                        print(f"    {AZUL}ID: {msg.get('id')}{RESET}\n")

                print(f"{AZUL}---------------------------------------------------{RESET}")
                opcion = input("Opción (n° / q / Enter): ").strip().lower()
                
                if opcion == 'q':
                    break
                elif opcion.isdigit():
                    num = int(opcion)
                    if 1 <= num <= len(mensajes):
                        msg_id = mensajes[num-1]['id']
                        detalle_resp = requests.get(f"https://api.mail.tm/messages/{msg_id}", headers=headers, timeout=12)
                        if detalle_resp.status_code == 200:
                            detalle = detalle_resp.json()
                            limpiar()
                            print(f"{AZUL}---------------------------------------------------{RESET}")
                            print(f"{VERDE}De:{RESET} {detalle.get('from', {}).get('address', '')}")
                            print(f"{VERDE}Asunto:{RESET} {detalle.get('subject', '')}")
                            print(f"{AZUL}---------------------------------------------------{RESET}")
                            print(detalle.get('text') or detalle.get('html') or "Sin contenido")
                            print(f"{AZUL}---------------------------------------------------{RESET}")
                            input("\nEnter para volver a la bandeja...")
                        else:
                            print(f"{ROJO}❌ No se pudo leer el mensaje{RESET}")
                            time.sleep(2)
        except Exception as e:
            print(f"{ROJO}❌ Error: {e}{RESET}")
            time.sleep(2)

def main():
    global correo_actual, token_actual, dominios
    obtener_dominios()

    while True:
        limpiar()
        print(f"{AZUL}==================== MENÚ PRINCIPAL ===================={RESET}")
        print(f"{VERDE}[ 1 ]{RESET} Generar correo {VERDE}ALEATORIO{RESET}")
        print(f"{VERDE}[ 2 ]{RESET} Generar correo {VERDE}MANUAL{RESET}")
        print(f"{VERDE}[ 3 ]{RESET} {AZUL}📩 Ver correos recibidos{RESET}")
        print(f"{VERDE}[ 4 ]{RESET} {VERDE_OSCURO}ℹ️ Ver dominios{RESET}")
        print(f"{VERDE}[ 5 ]{RESET} {AMARILLO}🔄 Actualizar dominios{RESET}")
        print(f"{VERDE}[ 6 ]{RESET} {CYAN}📜 Ver historial de correos{RESET}")
        print(f"{VERDE}[ 7 ]{RESET} {ROJO}🗑️  Limpiar historial{RESET}")
        print(f"{VERDE}[ 0 ]{RESET} {ROJO}Salir{RESET}")
        print(f"{AZUL}========================================================={RESET}")

        if correo_actual:
            print(f"{TEXTO}📌 Correo actual: {VERDE}{correo_actual}{RESET}")

        opcion = input("\nElige una opción: ").strip()

        if opcion in ('1', '2'):
            limpiar()
            if not dominios: obtener_dominios()
            print(f"{TEXTO}Selecciona dominio:{RESET}\n")
            for i, d in enumerate(dominios, 1):
                print(f"  {VERDE}{i}{RESET}) @ {d}")
            try:
                dom_sel = input("\nNúmero de dominio (o Enter para el 1): ").strip()
                idx = int(dom_sel) - 1 if dom_sel else 0
                if idx < 0 or idx >= len(dominios): idx = 0
            except:
                idx = 0

            if opcion == '1':
                usuario = generar_aleatorio()
            else:
                usuario = input("Nombre de usuario: ").strip().lower()
                usuario = ''.join(c for c in usuario if c.isalnum() or c in '._-')
                if not usuario: continue

            passwd = generar_password()
            print(f"\n{AMARILLO}⏳ Creando cuenta en Mail.tm...{RESET}")
            if crear_cuenta_mail_tm(usuario, dominios[idx], passwd):
                print(f"\n✅ Correo generado: {VERDE}{correo_actual}{RESET}")
                print(f"{CYAN}🔑 Contraseña: {password_actual}{RESET}")
                copiar_portapapeles(correo_actual)
                guardar_historial(correo_actual)
            else:
                print(f"\n{ROJO}❌ Error al crear la cuenta.{RESET}")
                input("Enter...")

        elif opcion == '3':
            ver_correos_recibidos()
        elif opcion == '4':
            limpiar()
            for i, d in enumerate(dominios, 1):
                print(f" {VERDE}{i}.{RESET} @ {d}")
            input("\nEnter...")
        elif opcion == '5':
            obtener_dominios()
        elif opcion == '6':
            ver_historial()
            input("\nEnter...")
        elif opcion == '7':
            confirmar = input(f"{ROJO}¿Borrar historial? (s/n): {RESET}").lower()
            if confirmar == 's': limpiar_historial()
        elif opcion == '0':
            sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{VERDE}👋 Saliendo...{RESET}")
        sys.exit(0)