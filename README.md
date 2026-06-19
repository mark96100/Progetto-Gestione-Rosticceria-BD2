# Progetto Gestione Rosticceria - Basi di Dati II

Un'applicazione desktop con interfaccia grafica (GUI) sviluppata in Python per la gestione di una rosticceria/pizzeria. Il progetto si interfaccia con un database **MongoDB** per gestire l'inventario delle pizze e gli ordini dei clienti, implementando operazioni CRUD e query complesse tramite aggregation pipeline.

Questo progetto è stato realizzato per il corso di Basi di Dati II.

## 🚀 Funzionalità Principali

* **Gestione Pizze**: Inserimento, modifica, eliminazione e visualizzazione del catalogo delle pizze (ID, nome, categoria, ingredienti, prezzo e dimensione).
* **Gestione Ordini**: Inserimento, modifica, eliminazione e visualizzazione degli ordini dei clienti. Gli ordini sono collegati alle pizze tramite un ID e includono il calcolo automatico del prezzo totale.
* **Ricerca e Filtri**: Possibilità di cercare pizze e ordini per nome.
* **Query Avanzate**: Utilizzo di aggregazioni MongoDB (`$lookup`, `$match`) per effettuare query JOIN e mostrare i dettagli combinati di ordini e pizze.

## 🛠️ Tecnologie Utilizzate

* **Linguaggio**: Python 3.x
* **Database**: MongoDB (locale, porta standard `27017`)
* **Librerie Python**:
  * `pymongo` (per l'interazione con MongoDB)
  * `customtkinter` (per l'interfaccia grafica moderna in dark mode)
  * `threading`, `json`, `datetime`, `re` (librerie standard)

## 📋 Prerequisiti

Per eseguire correttamente il progetto, assicurati di avere installato:
1. [Python](https://www.python.org/downloads/) (versione 3.7 o superiore)
2. [MongoDB Community Server](https://www.mongodb.com/try/download/community) in esecuzione sulla tua macchina locale (localhost:27017)

## ⚙️ Installazione e Configurazione

1. Clona questo repository sul tuo computer (o scarica lo ZIP):
   ```bash
   git clone https://github.com/mark96100/Progetto-Gestione-Rosticceria-BD2.git
   cd Progetto-Gestione-Rosticceria-BD2
   ```

2. Installa le dipendenze Python necessarie (si consiglia l'utilizzo di un ambiente virtuale come `venv`):
   ```bash
   pip install -r requirements.txt
   ```

3. Assicurati che il demone di MongoDB (`mongod`) sia in esecuzione in background.

4. Avvia l'applicazione:
   ```bash
   python gestioneRosticceria.py
   ```

## 🗂 Struttura del Progetto

* `gestioneRosticceria.py`: Il file principale che contiene sia la logica di connessione al database che l'interfaccia grafica (GUI).
* `pizza_sales.csv`: Un dataset di esempio (probabilmente usato per l'importazione iniziale dei dati nel database o per analisi dei dati).

## 💡 Utilizzo dell'applicazione

L'interfaccia si divide in tre sezioni principali:

1. **Gestione (CRUD) di Pizze e Ordini**:
   * Utilizza i menu a tendina in alto per scegliere il **Tipo** ("Pizza" o "Ordine") e l'**Azione** ("Inserisci", "Modifica", "Elimina"). I campi di input si aggiorneranno automaticamente in base alla scelta.
   * **Inserimento/Modifica Ordini**: Durante l'inserimento di un ordine, il sistema verifica automaticamente che l'ID e il nome della pizza combacino, e calcola in automatico il **prezzo totale** prelevando il prezzo unitario dal catalogo pizze. Registra anche data e ora attuali.
   * **Eliminazione Sicura**: Per prevenire errori, l'eliminazione richiede una conferma esatta dei dati (es. ID e Nome della pizza contemporaneamente, o ID Ordine, ID Pizza e Nome per gli ordini).
   * Compila i dati e clicca su **Procedi**. Un pop-up ti confermerà l'esito o ti segnalerà eventuali errori (es. ID già esistente, ID non trovato).

2. **Ricerca Avanzata (Join)**:
   * La sezione **"Cerca pizze in ordini"** permette di inserire il nome di una pizza per trovare tutti gli ordini associati.
   * Utilizza la funzione `$lookup` di MongoDB per combinare le due collezioni, mostrando sia i dettagli dell'ordine che informazioni aggiuntive della pizza (Categoria e Ingredienti) in un'unica vista.

3. **Filtri e Visualizzazione Dati**:
   * L'elenco in basso mostra tutti i documenti della collezione attualmente selezionata (Pizze o Ordini).
   * **Filtra**: Inserisci un nome per restringere i risultati visualizzati in tempo reale e premi "Cerca per nome".
   * **Reset**: Clicca su "Reset" per rimuovere i filtri e tornare alla visualizzazione completa dei documenti. In fondo alla lista, è sempre presente il conteggio totale dei risultati trovati.
