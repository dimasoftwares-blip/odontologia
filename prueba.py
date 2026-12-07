import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

# Configuración de apariencia
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

ventana = ctk.CTk()
ventana.geometry("1200x600")
ventana.title("Sistema Odontológico - Selección de Dientes")
ventana.resizable(False, False)

# Configurar grid para centrar los dientes
ventana.grid_columnconfigure(0, weight=1)
ventana.grid_rowconfigure(2, weight=1)

# Título
titulo = ctk.CTkLabel(ventana, text="Seleccione un Diente", 
                     font=ctk.CTkFont(size=24, weight="bold"))
titulo.grid(row=0, column=0, pady=20)

# Frame para contener los dientes
frame_dientes = ctk.CTkFrame(ventana, fg_color="transparent")
frame_dientes.grid(row=1, column=0, padx=20, pady=10)

# Frame para la información del diente seleccionado
frame_info = ctk.CTkFrame(ventana, width=400, height=150)
frame_info.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")
frame_info.grid_propagate(False)

# Etiqueta para mostrar información del diente seleccionado
info_label = ctk.CTkLabel(frame_info, text="Ningún diente seleccionado", 
                         font=ctk.CTkFont(size=16),
                         wraplength=380, justify="left")
info_label.pack(expand=True, padx=20, pady=20)

# Diccionario para mapear números de dientes a sus nombres
nombres_dientes = {
    1: "Incisivo Central Superior Derecho",
    2: "Incisivo Lateral Superior Derecho",
    3: "Canino Superior Derecho",
    4: "Primer Premolar Superior Derecho",
    5: "Segundo Premolar Superior Derecho",
    6: "Primer Molar Superior Derecho",
    7: "Segundo Molar Superior Derecho",
    8: "Tercer Molar Superior Derecho",
    9: "Incisivo Central Superior Izquierdo",
    10: "Incisivo Lateral Superior Izquierdo",
    11: "Canino Superior Izquierdo",
    12: "Primer Premolar Superior Izquierdo",
    13: "Segundo Premolar Superior Izquierdo",
    14: "Primer Molar Superior Izquierdo",
    15: "Segundo Molar Superior Izquierdo",
    16: "Tercer Molar Superior Izquierdo",
    17: "Tercer Molar Inferior Izquierdo",
    18: "Segundo Molar Inferior Izquierdo",
    19: "Primer Molar Inferior Izquierdo",
    20: "Segundo Premolar Inferior Izquierdo",
    21: "Primer Premolar Inferior Izquierdo",
    22: "Canino Inferior Izquierdo",
    23: "Incisivo Lateral Inferior Izquierdo",
    24: "Incisivo Central Inferior Izquierdo",
    25: "Incisivo Central Inferior Derecho",
    26: "Incisivo Lateral Inferior Derecho",
    27: "Canino Inferior Derecho",
    28: "Primer Premolar Inferior Derecho",
    29: "Segundo Premolar Inferior Derecho",
    30: "Primer Molar Inferior Derecho",
    31: "Segundo Molar Inferior Derecho",
    32: "Tercer Molar Inferior Derecho"
}

# Diccionario para almacenar el estado de cada diente
estados_dientes = {}

# Función para abrir la ventana de estado del diente
def abrir_ventana_estado(numero_diente):
    ventana_estado = ctk.CTkToplevel(ventana)
    ventana_estado.title(f"Estado del Diente {numero_diente}")
    ventana_estado.geometry("500x600")
    ventana_estado.resizable(False, False)
    ventana_estado.grab_set()  # Hace la ventana modal
    
    # Centrar la ventana emergente
    ventana_estado.transient(ventana)
    x = ventana.winfo_x() + (ventana.winfo_width() - 400) // 2
    y = ventana.winfo_y() + (ventana.winfo_height() - 300) // 2
    ventana_estado.geometry(f"+{x}+{y}")
    
    # Título
    titulo_estado = ctk.CTkLabel(ventana_estado, 
                                text=f"Seleccione el estado para el diente {numero_diente}",
                                font=ctk.CTkFont(size=16, weight="bold"))
    titulo_estado.pack(pady=20)
    
    # Frame para opciones de estado
    frame_opciones = ctk.CTkFrame(ventana_estado, fg_color="transparent")
    frame_opciones.pack(pady=20, padx=40, fill="both", expand=True)
    
    # Variable para almacenar la selección
    estado_seleccionado = ctk.StringVar(value=estados_dientes.get(numero_diente, "Ninguno"))
    
    # Función para guardar el estado seleccionado
    def guardar_estado():
        estado = estado_seleccionado.get()
        estados_dientes[numero_diente] = estado
        actualizar_interfaz_diente(numero_diente, estado)
        ventana_estado.destroy()
    
    # Opciones de estado con colores representativos
    opciones_estado = [
        ("Perfecto", "perfecto", "#2ECC71"),
        ("Bueno", "bueno", "#3498DB"),
        ("Regular", "regular", "#F39C12"),
        ("Dañado", "dañado", "#E67E22"),
        ("Muy Dañado", "muy_dañado", "#E74C3C")
    ]
    
    # Crear botones de opción
    for texto, valor, color in opciones_estado:
        opcion = ctk.CTkRadioButton(frame_opciones, text=texto, value=valor,
                                   variable=estado_seleccionado,
                                   fg_color=color, hover_color=color,
                                   font=ctk.CTkFont(size=14))
        opcion.pack(pady=8, anchor="w")
    
    # Botones de acción
    frame_botones = ctk.CTkFrame(ventana_estado, fg_color="transparent")
    frame_botones.pack(pady=20)
    
    btn_guardar = ctk.CTkButton(frame_botones, text="Guardar", 
                               command=guardar_estado,
                               fg_color="#2ECC71", hover_color="#27AE60")
    btn_guardar.pack(side="left", padx=10)
    
    btn_cancelar = ctk.CTkButton(frame_botones, text="Cancelar", 
                                command=ventana_estado.destroy,
                                fg_color="#95A5A6", hover_color="#7F8C8D")
    btn_cancelar.pack(side="left", padx=10)

# Función para actualizar la interfaz según el estado del diente
def actualizar_interfaz_diente(numero_diente, estado):
    nombre = nombres_dientes.get(numero_diente, f"Diente {numero_diente}")
    
    # Colores según el estado
    colores_estado = {
        "perfecto": "#2ECC71",
        "bueno": "#3498DB",
        "regular": "#F39C12",
        "dañado": "#E67E22",
        "muy_dañado": "#E74C3C",
        "Ninguno": "#3B8ED0"
    }
    
    color = colores_estado.get(estado, "#3B8ED0")
    
    # Actualizar la información mostrada
    if estado != "Ninguno":
        info_label.configure(text=f"Diente {numero_diente}: {nombre}\nEstado: {estado.capitalize()}")
    else:
        info_label.configure(text=f"Diente {numero_diente}: {nombre}")
    
    # Actualizar el color del botón del diente
    for widget in frame_dientes.winfo_children():
        if isinstance(widget, ctk.CTkFrame):
            for child in widget.winfo_children():
                if isinstance(child, ctk.CTkButton) and child._text == str(numero_diente):
                    child.configure(fg_color=color, hover_color=color)

# Función para manejar la selección de dientes
def on_button_click(numero_diente):
    abrir_ventana_estado(numero_diente)

# Crear los botones de dientes en forma de arco dental superior
frame_superior = ctk.CTkFrame(frame_dientes, fg_color="transparent")
frame_superior.pack(pady=(0, 10))

# Dientes superiores (16 a 11 y 21 a 26 en odontología)
dientes_superiores = [8, 7, 6, 5, 4, 3, 2, 1, 9, 10, 11, 12, 13, 14, 15, 16]

for i, num in enumerate(dientes_superiores):
    boton = ctk.CTkButton(frame_superior, text=str(num), width=60, height=60,
                         fg_color="#3B8ED0", hover_color="#36719F",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         command=lambda n=num: on_button_click(n))
    boton.grid(row=0, column=i, padx=2)

# Crear los botones de dientes en forma de arco dental inferior
frame_inferior = ctk.CTkFrame(frame_dientes, fg_color="transparent")
frame_inferior.pack(pady=(10, 0))

# Dientes inferiores (46 a 41 y 31 a 36 en odontología)
dientes_inferiores = [24, 23, 22, 21, 20, 19, 18, 17, 25, 26, 27, 28, 29, 30, 31, 32]

for i, num in enumerate(dientes_inferiores):
    boton = ctk.CTkButton(frame_inferior, text=str(num), width=60, height=60,
                         fg_color="#3B8ED0", hover_color="#36719F",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         command=lambda n=num: on_button_click(n))
    boton.grid(row=0, column=i, padx=2)

# Botón para limpiar selección
def limpiar_seleccion():
    info_label.configure(text="Ningún diente seleccionado")
    for widget in frame_dientes.winfo_children():
        if isinstance(widget, ctk.CTkFrame):
            for child in widget.winfo_children():
                if isinstance(child, ctk.CTkButton):
                    child.configure(fg_color="#3B8ED0", hover_color="#36719F")

boton_limpiar = ctk.CTkButton(ventana, text="Limpiar Selección", 
                             command=limpiar_seleccion,
                             fg_color="#E74C3C", hover_color="#C0392B")
boton_limpiar.grid(row=3, column=0, pady=10)

ventana.mainloop()