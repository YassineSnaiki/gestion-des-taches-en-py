import tkinter as tk
from tkinter import messagebox
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Boolean, select, insert, delete, update



engine = create_engine(f'postgresql://postgres:aaaa@localhost:5432/todo_db', echo=False)
metadata = MetaData()


tasks = Table(
    'tasks', metadata,
    Column('id', Integer, primary_key=True),
    Column('description', String),
    Column('status', Boolean, default=False),
)


metadata.create_all(engine)



def add_task():
    desc = entry.get()
    if desc.strip() == "":
        messagebox.showwarning("Erreur", "La description est vide.")
        return
    with engine.begin() as conn:  # <-- begin() instead of connect()
        conn.execute(insert(tasks).values(description=desc, status=False))
    entry.delete(0, tk.END)
    load_tasks()


def load_tasks():
    listbox.delete(0, tk.END)
    with engine.connect() as conn:
        result = conn.execute(select(tasks))
        for row in result:
            status = "Terminée" if row.status else "En cours"
            listbox.insert(tk.END, f"{row.id}. {row.description} [{status}]")

def delete_task():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Erreur", "Sélectionne une tâche à supprimer.")
        return
    task_id = int(listbox.get(selection[0]).split('.')[0])
    with engine.begin() as conn:  # commit after delete
        conn.execute(delete(tasks).where(tasks.c.id == task_id))
    load_tasks()


def mark_done():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Erreur", "Sélectionne une tâche à marquer comme terminée.")
        return
    task_id = int(listbox.get(selection[0]).split('.')[0])
    with engine.begin() as conn:  # commit after update
        conn.execute(update(tasks).where(tasks.c.id == task_id).values(status=True))
    load_tasks()




root = tk.Tk()
root.title("To-Do List (Débutant)")
root.geometry("400x400")

entry = tk.Entry(root, width=30)
entry.pack(pady=10)

btn_add = tk.Button(root, text="Ajouter une tâche", command=add_task)
btn_add.pack(pady=5)

listbox = tk.Listbox(root, width=50)
listbox.pack(pady=10)

btn_done = tk.Button(root, text="Marquer comme terminée", command=mark_done)
btn_done.pack(pady=5)

btn_delete = tk.Button(root, text="Supprimer la tâche", command=delete_task)
btn_delete.pack(pady=5)

btn_refresh = tk.Button(root, text="Rafraîchir", command=load_tasks)
btn_refresh.pack(pady=5)

load_tasks()

root.mainloop()
