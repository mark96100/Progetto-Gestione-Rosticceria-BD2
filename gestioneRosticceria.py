import re

import customtkinter as ctk
from tkinter import messagebox
from pymongo import MongoClient
import threading
import time
import datetime
import json

client = MongoClient("mongodb://localhost:27017/")
db = client["rosticceria"]
pizza_collection = db["pizza"]
ordine_collection = db["ordine"]

def show_message(title, text):
    popup = ctk.CTkToplevel(root)
    popup.geometry("400x200")
    popup.title(title)
    label = ctk.CTkLabel(popup, text=text)
    label.pack(expand=True)
    popup.attributes('-topmost', True)
    popup.after(5000, popup.destroy)
    
def insert_order(order_id, pizza_id, pizza_name, quantity, pizza_size):
    pizza = pizza_collection.find_one({"pizza_id": pizza_id})
    if not pizza:
        show_message("Errore", "Pizza non trovata.")
        return

    # Controlla che anche il nome corrisponda
    if pizza["pizza_name"].lower() != pizza_name.lower():
        show_message("Errore", f"Il nome pizza '{pizza_name}' non corrisponde alla pizza con ID {pizza_id}. \nNome atteso: '{pizza['pizza_name']}'.")
        return
    now = datetime.datetime.now()
    total_price = pizza["unit_price"] * quantity
    ordine = {
        "order_id": order_id,
        "pizza_id": pizza_id,
        "pizza_name": pizza_name,
        "quantity": quantity,
        "order_date": now.strftime("%Y-%m-%d"),
        "order_time": now.strftime("%H:%M:%S"),
        "total_price": total_price,
        "pizza_size": pizza_size
    }
    ordine_collection.insert_one(ordine)
    show_message("Successo", "Ordine inserito!")

def view_joined_orders():
    listbox.delete("1.0", "end")
    pizza_name = entry_join_pizza_id.get().strip()
    if not pizza_name:
        show_message("Errore", "Inserisci un nome pizza valido.")
        return
    pipeline = [
        {"$match": {"pizza_name": {"$regex": pizza_name, "$options": "i"}}},
        {"$lookup": {
            "from": "pizza",
            "localField": "pizza_id",
            "foreignField": "pizza_id",
            "as": "pizza_info"
        }}
    ]
    results = ordine_collection.aggregate(pipeline)
    count = 0
    for item in results:
        count += 1
        text = {
            "Order ID": item.get("order_id"),
            "Pizza": item.get("pizza_name"),
            "Quantità": item.get("quantity"),
            "Totale": f"{item.get('total_price')}€",
            "Data": item.get("order_date"),
            "Ora": item.get("order_time")
        }
        if item.get("pizza_info"):
            pizza_data = item["pizza_info"][0]
            text.update({
                "Categoria": pizza_data.get("pizza_category"),
                "Ingredienti": pizza_data.get("pizza_ingredients")
            })
        json_text = json.dumps(text, ensure_ascii=False, indent=4)
        listbox.insert("end", json_text + "\n" + "-"*60 + "\n")
    if count == 0:
        listbox.insert("end", "Nessun ordine trovato.")
    results_label.configure(text=f"Risultati trovati: {count}")

def process_action():
    tipo = tipo_var.get()
    action = action_var.get()
    try:
        pizza_id = int(entry_pizza_id.get())
    except ValueError:
        show_message("Errore", "Pizza ID non valido.")
        return

    if tipo == "Pizza":
        pizza_name = entry_pizza_name.get()
        if action == "Elimina":
            result = pizza_collection.delete_one({
                "pizza_id": pizza_id,
                "pizza_name": {"$regex": f"^{re.escape(pizza_name)}$", "$options": "i"}
            })
            if result.deleted_count == 0:
                show_message("Errore", "Nessuna pizza trovata con questo ID e nome.")
                return
            show_message("Successo", "Pizza eliminata!")
        else:
            try:
                unit_price = float(entry_unit_price.get())
                pizza_category = entry_pizza_category.get()
                pizza_ingredients = entry_pizza_ingredients.get()
                pizza_size = pizza_size_var.get()
            except Exception:
                show_message("Errore", "Dati pizza non validi.")
                return

            if action == "Inserisci":
                if pizza_collection.find_one({"pizza_id": pizza_id}):
                    show_message("Errore", "Questo Pizza ID esiste già.")
                    return
                try:
                    pizza_collection.insert_one({
                        "pizza_id": pizza_id,
                        "unit_price": unit_price,
                        "pizza_name": pizza_name,
                        "pizza_category": pizza_category,
                        "pizza_ingredients": pizza_ingredients,
                        "pizza_size": pizza_size
                    })
                    show_message("Successo", "Pizza inserita!")
                except Exception as e:
                    show_message("Errore", f"Inserimento fallito: {e}")
            elif action == "Modifica":
                pizza_collection.update_one({"pizza_id": pizza_id}, {"$set": {
                    "unit_price": unit_price,
                    "pizza_name": pizza_name,
                    "pizza_category": pizza_category,
                    "pizza_ingredients": pizza_ingredients,
                    "pizza_size": pizza_size
                }})
                show_message("Successo", "Pizza modificata!")

    elif tipo == "Ordine":
        pizza_name = entry_pizza_name.get()
        if action == "Elimina":
            try:
                order_id = int(entry_order_id.get())
                result = ordine_collection.delete_many({"order_id": order_id, "pizza_id": pizza_id, "pizza_name": pizza_name})
                if result.deleted_count > 0:
                    show_message("Successo", "Ordine eliminato!")
                else:
                    show_message("Errore", "Dati ordine non validi.")
            except:
                show_message("Errore", "Dati ordine non validi.")
        else:
            try:
                order_id = int(entry_order_id.get())
                quantity = int(entry_quantity.get())
                pizza_size = pizza_size_var.get()
            except Exception:
                show_message("Errore", "Dati ordine non validi.")
                return

            if action == "Inserisci":
                insert_order(order_id, pizza_id, pizza_name, quantity, pizza_size)
            elif action == "Modifica":
                pizza = pizza_collection.find_one({"pizza_id": pizza_id})
                if not pizza:
                    show_message("Errore", f"Pizza con ID {pizza_id} non trovata.")
                    return
                if pizza["pizza_name"].lower() != pizza_name.lower():
                    show_message("Errore", f"Il nome pizza '{pizza_name}' non corrisponde alla pizza con ID {pizza_id}. Nome atteso: '{pizza['pizza_name']}'.")
                    return
                total_price = pizza["unit_price"] * quantity
                ordine_collection.update_one({"order_id": order_id}, {"$set": {
                                "pizza_id": pizza_id,
                                "pizza_name": pizza_name,
                                "quantity": quantity,
                                "pizza_size": pizza_size,
                                "total_price": total_price
                            }})
                show_message("Successo", "Ordine modificato!")

    clear_entries()
    view_items()

def view_items():
    tipo = tipo_var.get()
    query = search_entry.get().strip().lower()
    listbox.delete("1.0", "end")
    count = 0

    if tipo == "Pizza":
        items = pizza_collection.find()
        for item in items:
            if query and query not in item["pizza_name"].lower():
                continue
            count += 1
            text = {
                "Pizza ID": int(item["pizza_id"]),
                "Nome": item["pizza_name"],
                "Prezzo": f"{item['unit_price']}€",
                "Categoria": item["pizza_category"],
                "Dimensione": item["pizza_size"],
                "Ingredienti": item["pizza_ingredients"]
            }
            listbox.insert("end", json.dumps(text, ensure_ascii=False, indent=4) + "\n" + "-"*60 + "\n")
    else:
        items = ordine_collection.find()
        for item in items:
            if query and query not in item["pizza_name"].lower():
                continue
            count += 1
            text = {
                "Order ID": int(item["order_id"]),
                "Pizza ID": int(item["pizza_id"]),
                "Pizza": item["pizza_name"],
                "Dimensione": item["pizza_size"],
                "Quantità": item["quantity"],
                "Totale": f"{item['total_price']}€",
                "Data": item["order_date"],
                "Ora": item["order_time"]
            }
            listbox.insert("end", json.dumps(text, ensure_ascii=False, indent=4) + "\n" + "-"*60 + "\n")
    results_label.configure(text=f"Risultati trovati: {count}")
    if count == 0:
        listbox.insert("end", "Nessun risultato trovato.")

def reset_view():
    listbox.delete("1.0", "end")
    search_entry.delete(0, "end")
    results_label.configure(text="")
    view_items()

def clear_entries():
    for entry in all_entries:
        entry.delete(0, "end")
    pizza_size_var.set("S")

def toggle_fields():
    tipo = tipo_var.get()
    action = action_var.get()
    for widget in all_widgets:
        widget.pack_forget()
    if tipo == "Pizza":
        if action == "Elimina":
            fields = [entry_pizza_id, entry_pizza_name]
        else:
            fields = [entry_pizza_id, entry_unit_price, entry_pizza_name, entry_pizza_category, entry_pizza_ingredients, pizza_size_menu]
    else:
        if action == "Elimina":
            fields = [entry_order_id, entry_pizza_id, entry_pizza_name]
        else:
            fields = [entry_order_id, entry_pizza_id, entry_pizza_name, entry_quantity, pizza_size_menu]
    for f in fields:
        f.pack(in_=form_frame, fill="x", padx=5, pady=2)
    view_items()

# GUI
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
root = ctk.CTk()
root.title("Gestione Rosticceria")
root.geometry("750x800")

frame = ctk.CTkFrame(root)
frame.pack(fill="both", expand=True, padx=20, pady=20)

action_var = ctk.StringVar(value="Inserisci")
tipo_var = ctk.StringVar(value="Pizza")

header = ctk.CTkFrame(frame)
header.pack(fill="x", pady=5)
header.columnconfigure((0, 1, 2, 3), weight=1)
ctk.CTkLabel(header, text="Azione").grid(row=0, column=0, padx=5, sticky="ew")
ctk.CTkOptionMenu(header, variable=action_var, values=["Inserisci", "Modifica", "Elimina"], command=lambda _: toggle_fields()).grid(row=0, column=1, padx=5, sticky="ew")
ctk.CTkLabel(header, text="Tipo").grid(row=0, column=2, padx=5, sticky="ew")
ctk.CTkOptionMenu(header, variable=tipo_var, values=["Pizza", "Ordine"], command=lambda _: toggle_fields()).grid(row=0, column=3, padx=5, sticky="ew")

form_frame = ctk.CTkFrame(frame)
form_frame.pack(fill="x", pady=5)

entry_order_id = ctk.CTkEntry(form_frame, placeholder_text="Order ID")
entry_pizza_id = ctk.CTkEntry(form_frame, placeholder_text="Pizza ID")
entry_unit_price = ctk.CTkEntry(form_frame, placeholder_text="Prezzo Unitario")
entry_pizza_name = ctk.CTkEntry(form_frame, placeholder_text="Nome Pizza")
entry_pizza_category = ctk.CTkEntry(form_frame, placeholder_text="Categoria")
entry_pizza_ingredients = ctk.CTkEntry(form_frame, placeholder_text="Ingredienti")
entry_quantity = ctk.CTkEntry(form_frame, placeholder_text="Quantità")
pizza_size_var = ctk.StringVar(value="S")
pizza_size_menu = ctk.CTkOptionMenu(form_frame, variable=pizza_size_var, values=["S", "M", "XL", "XXL"])

all_widgets = [entry_order_id, entry_pizza_id, entry_unit_price, entry_pizza_name, entry_pizza_category, entry_pizza_ingredients, entry_quantity, pizza_size_menu]
all_entries = [entry_order_id, entry_pizza_id, entry_unit_price, entry_pizza_name, entry_pizza_category, entry_pizza_ingredients, entry_quantity]

ctk.CTkButton(frame, text="Procedi", command=process_action).pack(pady=10, fill="x", padx=5)

ctk.CTkLabel(frame, text="Cerca pizze in ordini", anchor="w", justify="left").pack(fill="x", padx=5, pady=(5, 0))
join_frame = ctk.CTkFrame(frame)
join_frame.pack(fill="x", pady=10)
join_entry = ctk.CTkEntry(join_frame)
entry_join_pizza_id = ctk.CTkEntry(join_frame, placeholder_text="Nome Pizza")
entry_join_pizza_id.pack(side="left", fill="x", expand=True, padx=5)
ctk.CTkButton(join_frame, text="Cerca", command=view_joined_orders).pack(side="left", padx=5)

ctk.CTkLabel(frame, text="Filtra", anchor="w", justify="left").pack(fill="x", padx=5, pady=(5, 0))
search_frame = ctk.CTkFrame(frame)
search_frame.pack(fill="x", pady=10)
search_entry = ctk.CTkEntry(search_frame, placeholder_text="Nome Pizza")
search_entry.pack(side="left", fill="x", expand=True, padx=5)
ctk.CTkButton(search_frame, text="Cerca per nome", command=view_items).pack(side="left", padx=5)
ctk.CTkButton(search_frame, text="Reset", command=reset_view).pack(side="left", padx=5)

listbox = ctk.CTkTextbox(frame)
listbox.pack(fill="both", expand=True, padx=10, pady=10)
results_label = ctk.CTkLabel(frame, text="")
results_label.pack()

toggle_fields()
view_items()
root.mainloop()
