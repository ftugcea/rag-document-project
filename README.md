# Knowledge Assistant — LangGraph RAG

## English

A locally hosted RAG (Retrieval-Augmented Generation) application for asking questions about PDF and text documents. Uploaded files are indexed in a persistent Chroma vector database. A LangGraph workflow retrieves relevant content, generates an answer, and can use Tavily web search when more context is needed. Sources are shown with each answer.

### Features

- Upload PDF, TXT, and Markdown (`.md`, `.markdown`) files through the web interface
- Split documents into chunks and index them in Chroma with OpenAI embeddings
- Replace an earlier upload when a file with the same name is uploaded again
- Search uploaded documents first whenever uploaded files are available
- Grade retrieved content and use web search when the available context is insufficient
- Show document and web sources alongside generated answers
- Responsive chat interface

PDFs must contain selectable text. OCR for scanned, image-only PDFs is not currently supported.

### Technology stack

| Layer | Technologies |
| --- | --- |
| Backend and API | Python, standard-library `http.server` |
| Workflow orchestration | LangGraph |
| LLM and RAG components | LangChain, OpenAI chat models, OpenAI embeddings |
| Vector database | ChromaDB (`langchain-chroma`) |
| Web search | Tavily |
| Document processing | PyPDF, LangChain Text Splitters |
| Frontend | HTML, CSS, JavaScript |

### Requirements

- Python 3 and `pip`
- An OpenAI API key (`OPENAI_API_KEY`)
- A Tavily API key (`TAVILY_API_KEY`) if web search is needed

Add the keys to a `.env` file in the project root. Do not commit this file.

```dotenv
OPENAI_API_KEY=...
TAVILY_API_KEY=...
```

### Installation and startup

From the project root, create and activate a virtual environment, install dependencies, and start the server.

macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python server.py
```

Open <http://127.0.0.1:8000> in your browser. By default, the server is only accessible from the local machine.

### Using the app

1. Click **Add document** in the sidebar or the upload button in the top bar.
2. Select one or more PDF, TXT, or Markdown files.
3. After indexing is complete, the files appear in the document list.
4. Ask a question about their contents in the chat. The answer includes its sources.

The limit is 15 MB per file and 25 MB per upload request. Uploaded content is stored in the local `.chroma/` directory. Uploading a file with the same name replaces its previously indexed content.

On first startup, if the Chroma collection is empty, the app attempts to load three sample web pages defined in `ingestion.py`. If they cannot be reached, the UI still starts and local documents can be uploaded.

### RAG workflow

1. The question is sent to LangGraph.
2. If user documents are available, vector search runs against the document collection. Otherwise, the question is routed to the sample knowledge base or web search.
3. Retrieved chunks are graded for relevance.
4. Relevant chunks are used as context for answer generation. Web search may add context when the retrieved content is insufficient.
5. The generated answer is checked for grounding and relevance to the question.
6. The answer and source information are returned to the frontend.

### API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Reports that the server is running. |
| `GET` | `/api/documents` | Lists uploaded documents and their chunk counts. |
| `POST` | `/api/documents` | Uploads and indexes files as `multipart/form-data`. |
| `POST` | `/api/ask` | Generates an answer for a question in a JSON request body. |

Example request to `/api/ask`:

```json
{
  "question": "What are the main findings in the document I uploaded?"
}
```

The `/api/ask` response contains an `answer` string and a `sources` array.

### Project structure

```text
.
├── graph/
│   ├── chains/          # Routing, generation, and grading chains
│   ├── nodes/           # Retrieval, grading, web search, and generation nodes
│   ├── graph.py         # LangGraph workflow
│   └── state.py         # Workflow state
├── web/
│   ├── index.html       # Chat and document upload interface
│   ├── styles.css       # Interface styles
│   └── app.js           # Chat and upload client logic
├── ingestion.py         # Chroma store, text extraction, and indexing
├── server.py            # Local HTTP server and API
├── requirements.txt     # Python dependencies
└── .chroma/             # Local persistent vector database (created at runtime)
```

### Troubleshooting

- For `ModuleNotFoundError`, activate `.venv` and run `python -m pip install -r requirements.txt`. The terminal prompt should show `(.venv)` instead of Anaconda `(base)`.
- If PDF upload reports that `pypdf` is missing, run `python -m pip install pypdf` in the active environment.
- If answer generation fails, check the API keys in `.env` and the error output in the terminal.
- Tavily is required for web search. Retrieval from uploaded documents can still work when web search is unavailable.

---

## Deutsch

Eine lokal gehostete RAG-Anwendung (Retrieval-Augmented Generation), mit der Fragen zu PDF- und Textdokumenten gestellt werden können. Hochgeladene Dateien werden dauerhaft in einer Chroma-Vektordatenbank indexiert. Ein LangGraph-Workflow ruft relevante Inhalte ab, erstellt Antworten und kann bei Bedarf die Tavily-Websuche für zusätzlichen Kontext nutzen. Die Quellen werden zusammen mit jeder Antwort angezeigt.

### Funktionen

- PDF-, TXT- und Markdown-Dateien (`.md`, `.markdown`) über die Weboberfläche hochladen
- Dokumente in Abschnitte aufteilen und mit OpenAI-Embeddings in Chroma indexieren
- Eine frühere Datei ersetzen, wenn erneut eine Datei mit demselben Namen hochgeladen wird
- Hochgeladene Dokumente bevorzugt durchsuchen, sobald Dateien vorhanden sind
- Abgerufene Inhalte bewerten und bei unzureichendem Kontext eine Websuche verwenden
- Dokument- und Webquellen zusammen mit den Antworten anzeigen
- Responsive Chat-Oberfläche

PDF-Dateien müssen auswählbaren Text enthalten. OCR für gescannte PDFs, die nur aus Bildern bestehen, wird derzeit nicht unterstützt.

### Verwendete Technologien

| Bereich | Technologien |
| --- | --- |
| Backend und API | Python, Standardbibliothek `http.server` |
| Workflow-Orchestrierung | LangGraph |
| LLM- und RAG-Komponenten | LangChain, OpenAI-Chatmodelle, OpenAI-Embeddings |
| Vektordatenbank | ChromaDB (`langchain-chroma`) |
| Websuche | Tavily |
| Dokumentverarbeitung | PyPDF, LangChain Text Splitters |
| Frontend | HTML, CSS, JavaScript |

### Voraussetzungen

- Python 3 und `pip`
- Ein OpenAI-API-Schlüssel (`OPENAI_API_KEY`)
- Ein Tavily-API-Schlüssel (`TAVILY_API_KEY`), falls die Websuche verwendet werden soll

Tragen Sie die Schlüssel in eine `.env`-Datei im Projektstammverzeichnis ein. Diese Datei darf nicht versioniert werden.

```dotenv
OPENAI_API_KEY=...
TAVILY_API_KEY=...
```

### Installation und Start

Erstellen und aktivieren Sie im Projektstammverzeichnis eine virtuelle Umgebung, installieren Sie die Abhängigkeiten und starten Sie den Server.

macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python server.py
```

Öffnen Sie <http://127.0.0.1:8000> im Browser. Standardmäßig ist der Server nur auf dem lokalen Rechner erreichbar.

### Verwendung

1. Klicken Sie in der Seitenleiste auf **Dokument hinzufügen** oder verwenden Sie die Upload-Schaltfläche in der oberen Leiste.
2. Wählen Sie eine oder mehrere PDF-, TXT- oder Markdown-Dateien aus.
3. Nach der Indizierung erscheinen die Dateien in der Dokumentliste.
4. Stellen Sie im Chat eine Frage zu deren Inhalten. Die Antwort enthält die verwendeten Quellen.

Die Grenze liegt bei 15 MB pro Datei und 25 MB pro Upload-Anfrage. Hochgeladene Inhalte werden lokal im Verzeichnis `.chroma/` gespeichert. Wird eine Datei mit demselben Namen erneut hochgeladen, ersetzt sie den zuvor indexierten Inhalt.

Beim ersten Start versucht die Anwendung, drei in `ingestion.py` definierte Beispiel-Webseiten zu laden, sofern die Chroma-Sammlung leer ist. Sind diese Seiten nicht erreichbar, startet die Oberfläche trotzdem und lokale Dokumente können hochgeladen werden.

### RAG-Workflow

1. Die Frage wird an LangGraph übergeben.
2. Sind hochgeladene Dokumente vorhanden, wird eine Vektorsuche in der Dokumentensammlung ausgeführt. Andernfalls wird die Frage an die Beispieldatenbank oder die Websuche weitergeleitet.
3. Die abgerufenen Textabschnitte werden auf Relevanz geprüft.
4. Relevante Abschnitte dienen als Kontext für die Antwortgenerierung. Wenn der gefundene Inhalt nicht ausreicht, kann eine Websuche zusätzlichen Kontext liefern.
5. Die generierte Antwort wird auf Quellenbezug und Relevanz zur Frage geprüft.
6. Antwort und Quelleninformationen werden an das Frontend zurückgegeben.

### API-Endpunkte

| Methode | Pfad | Beschreibung |
| --- | --- | --- |
| `GET` | `/api/health` | Meldet, dass der Server läuft. |
| `GET` | `/api/documents` | Listet hochgeladene Dokumente und deren Abschnittszahlen auf. |
| `POST` | `/api/documents` | Lädt Dateien als `multipart/form-data` hoch und indexiert sie. |
| `POST` | `/api/ask` | Erstellt eine Antwort auf eine Frage aus einem JSON-Anfragekörper. |

Beispiel für eine Anfrage an `/api/ask`:

```json
{
  "question": "Was sind die wichtigsten Ergebnisse in meinem hochgeladenen Dokument?"
}
```

Die Antwort von `/api/ask` enthält ein `answer`-Feld und ein `sources`-Array.

### Projektstruktur

```text
.
├── graph/
│   ├── chains/          # Routing-, Generierungs- und Bewertungs-Chains
│   ├── nodes/           # Retrieval, Bewertung, Websuche und Generierung
│   ├── graph.py         # LangGraph-Workflow
│   └── state.py         # Workflow-Zustand
├── web/
│   ├── index.html       # Chat- und Dokumenten-Upload-Oberfläche
│   ├── styles.css       # Oberflächenstile
│   └── app.js           # Chat- und Upload-Logik im Browser
├── ingestion.py         # Chroma-Speicher, Textextraktion und Indexierung
├── server.py            # Lokaler HTTP-Server und API
├── requirements.txt     # Python-Abhängigkeiten
└── .chroma/             # Lokale persistente Vektordatenbank (wird zur Laufzeit erstellt)
```

### Fehlerbehebung

- Bei `ModuleNotFoundError` aktivieren Sie `.venv` und führen Sie `python -m pip install -r requirements.txt` aus. Im Terminal sollte `(.venv)` statt Anaconda `(base)` angezeigt werden.
- Meldet der PDF-Upload, dass `pypdf` fehlt, führen Sie `python -m pip install pypdf` in der aktiven Umgebung aus.
- Schlägt die Antwortgenerierung fehl, prüfen Sie die API-Schlüssel in `.env` und die Fehlermeldung im Terminal.
- Für die Websuche wird Tavily benötigt. Das Retrieval aus hochgeladenen Dokumenten kann weiterhin funktionieren, wenn die Websuche nicht verfügbar ist.
