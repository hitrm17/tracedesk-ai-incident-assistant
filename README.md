# TraceDesk

**Search troubleshooting guides for Python and SQLite pipeline failures.** Paste a redacted error or describe a symptom. TraceDesk ranks 15 runbooks, cites the recommended check and shows how to verify a fix. If two guides are too close to call, it asks for clarification.

[Try the notebook](Walkthrough.ipynb) · [Browse runbooks](data/guides.txt) · [Inspect benchmark results](results.json) · [Run locally](#run-locally)

![Example of a foreign key error and the matching SQL02 runbook](assets/example.svg)

## Try three inputs

Download the repository with **Code → Download ZIP**, extract it and open **docs/index.html** in a browser. The demo runs on your device without an account, an API key or a Python installation. Keep the area set to **All** and use the example buttons.

| Example | What you should see | Why |
| --- | --- | --- |
| SQLite | **SQL02 / inspect** | A foreign key constraint failure points to missing parent records. |
| Ambiguous | **Needs clarification** | Two SQLite guides have similar scores. The app shows alternatives without selecting a fix. |
| Unrelated | **No reliable match** | A leave request has little overlap with the runbooks. |

Try a new description such as `CSV export rejects an extra field`. Compare the matches before and after selecting CSV. Export the response as JSON to inspect the evidence.

## How the system decides

```mermaid
flowchart TD
    Q["Redacted incident"] --> T["Normalise text"]
    G["15 runbooks"] --> I["Build search index"]
    I --> R["Rank by TF-IDF and BM25"]
    T --> R
    R --> S{"Enough evidence?"}
    S -->|No| N["Ask for details"]
    S -->|Yes| M{"Clear lead?"}
    M -->|No| A["Show alternatives"]
    M -->|Yes| C["Cite the selected runbook"]
```

Each guide contains symptoms, an inspection step, a suggested action and a verification step. The index compares a query to the full text of each guide. A component filter can narrow the results.

- **Word TF-IDF** rewards distinctive words. **Character TF-IDF** finds shared word fragments. **BM25** accounts for term repetition and document length.
- The ranking score combines 74% word similarity, 16% character similarity and 10% scaled BM25. The weights and thresholds were chosen on the development examples. Scores measure relevance and have no probability interpretation.
- A score below 0.115 or insufficient shared terms blocks a recommendation. Two terms are required unless the match includes a named error such as KeyError. A lead below 0.025 triggers clarification.
- The default answer quotes the first check from a runbook. Users decide whether to act. TraceDesk never executes pasted text or modifies a production database.

See the [Python ranker](engine.py), [browser implementation](web/local.js) and [controlled exception generator](replay.py).

## Evaluation

The development set contains 15 exceptions reproduced in local Python and SQLite fixtures, 30 authored descriptions and 12 unrelated queries. A second, separate set contains one new paraphrase per guide and six unrelated questions. Each supported query has one reference guide.

| Supported queries | Word-only top 1 | Hybrid top 1 | Hybrid top 3 | Single answers shown | Correct answers shown |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development (45) | 44 | 44 | 45 | 41 | 40 |
| Additional set (15) | 13 | 14 | 15 | 12 | 12 |

**Ranking and recommendation are different decisions.** The hybrid search placed the right guide first for 14 of 15 new descriptions. The review rules allowed 12 single recommendations. All 12 were correct. The same rules withheld a single answer on all six unrelated prompts. These are small authored examples, so the results cannot establish performance on production tickets.

**Where it failed.** For `ValueError parsing int from price text with a dot`, the correct integer conversion guide ranked third, behind a decoding guide and another candidate. The evidence check withheld the answer. On the development set, one incorrect recommendation passed the checks. A useful next test would use independently labelled, redacted tickets from new systems.

[Development questions](data/challenge.json) · [Additional questions](data/holdout.json) · [All 78 decisions](results.json)

## Run locally

Use Python 3.11 or 3.12. On Windows, open **run.bat** to create an isolated environment, install dependencies and start the app. The first installation requires internet access. Alternatively, run these commands from the extracted folder.

**Windows Command Prompt**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python app.py --open
```

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py --open
```

The [local app](http://127.0.0.1:8012) serves the interactive interface. Open [API documentation](http://127.0.0.1:8012/docs) to try requests or use the following in a second Python session. Stop the server with Ctrl+C.

```python
import httpx

response = httpx.post(
    "http://127.0.0.1:8012/search",
    json={"query": "IntegrityError: FOREIGN KEY constraint failed", "area": "SQLite"},
)
response.raise_for_status()
print(response.json()["citation"])  # SQL02 / inspect
```

| Endpoint | Purpose |
| --- | --- |
| POST /search | Rank guides for a redacted query of 2–2,000 characters |
| GET /guides | Inspect the runbook library |
| GET /benchmark | Read the most recent saved evaluation |
| GET /health | Check that the service is running |

## Reproduce the checks

With the environment active, run these commands. Only the last command needs Node.js (22 or newer).

```sh
python -m unittest -v
python replay.py
python evaluate.py
python export_demo.py
node verify_demo.js
```

The replay uses a temporary database. Evaluation rewrites results.json. The export builds docs/index.html from the current index and web interface. The Node check compares the exported decisions against Python and exercises the five example buttons in a simulated browser document. You can also run the [walkthrough](Walkthrough.ipynb) in a Jupyter kernel with the dependencies installed.

The [GitHub Actions workflow](.github/workflows/verify.yml) runs the checks on pushes and pull requests. It also runs a Chromium smoke test and saves desktop and mobile screenshots as a workflow artifact. The static demo can be hosted through GitHub Pages by publishing the docs folder from the main branch.

<details>
<summary>Optional local model for step selection</summary>

The FastAPI version can send a redacted query and three retrieved steps to a running Ollama instance at 127.0.0.1:11434. Set TRACEDESK_MODEL to an installed model name before starting the server and enable the selector in the UI. A valid response can select only an existing step. Missing configuration, invalid replies and connection failures fall back to the inspection step. Connector tests use mocked responses. The benchmark and static demo use no language model.

</details>

## Scope

TraceDesk is an AI-assisted portfolio prototype with an original, small English-language runbook collection. It contains no customer tickets. Use redacted examples only. Keep the Python service local. Review the cited instructions before acting on any recommendation.
