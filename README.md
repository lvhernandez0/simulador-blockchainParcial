# 👤 Estudiante

Nombre:Laura Vanessa Hernandez Garcia
Codigo: 160004630

# Simulador de Blockchain

Este proyecto simula un sistema de minería distribuida con un servidor y varios mineros (workers).

## 📂 Componentes
- servidor.py → Coordina a los mineros y reparte el trabajo.
- worker_manager.py → Inicia múltiples procesos (mineros) que prueban distintos nonces(número usado una sola vez).
- mensaje.txt → Contiene el texto base para calcular la suma ASCII.

## 🧠 Lógica general
Cada minero prueba valores de `nonce` dentro de un rango asignado.
El servidor verifica si el hash cumple la condición `residuo % primo == objetivo`.

## ▶️ Ejecución
1. Editar el texto en:

   mensaje.txt

2. Ejecutar en una terminal para abrir primero el servidor:
 
   python3 servidor.py

3. Abrir otra terminal y ejecutar los mineros mediante:

   python3 worker_manager.py

4. Visualizar la solucion en la terminal servidor.py

