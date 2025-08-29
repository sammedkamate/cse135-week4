This application demonstrates user data collection, the MVC pattern, and data visualization.

### 1) Data Collection with `collector.js`

Captures user keyboard interactions in the browser and send them to the Flask backend, which stores them in MongoDB.

Flow summary:

- The page loads `collector.js` from `templates/index.html` and calls `init()`.
- `init()` sends a session payload to `POST /sessions` and attaches keyboard listeners.
- Each keydown/keyup triggers `handleKeyEvent` which posts to `POST /events`.

Relevant code snippets:

```1:16:static/collector.js
function getStaticInfo() {
  return {
    sessionId,
    timestamp: Date.now(),
    userAgent: navigator.userAgent || "",
    pageUrl: location.href,
  };
}
```

```33:49:static/collector.js
function handleKeyEvent(e, type) {
  const event = {
    type,
    key: e.key,
    code: e.code,
    altKey: e.altKey,
    ctrlKey: e.ctrlKey,
    metaKey: e.metaKey,
    shiftKey: e.shiftKey,
    timestamp: Date.now(),
  };

  // Send event immediately
  postJSON("/events", { sessionId, event });
}
```

```62:75:static/collector.js
async function init() {
  const staticInfo = getStaticInfo();
  await postJSON("/sessions", staticInfo);

  // Keyboard listeners
  window.addEventListener("keydown", (e) => handleKeyEvent(e, "keydown"), {
    passive: true,
  });
  window.addEventListener("keyup", (e) => handleKeyEvent(e, "keyup"), {
    passive: true,
  });
}
```

- A random `sessionId` is created for each page load or when the user clicks "Clear Session".
- A "session" document is created in the backend (`POST /sessions`).
- Each keyboard event is posted to the backend (`POST /events`) as an "event" document.
- `window.addEventListener('keydown' | 'keyup', handler)` attaches functions that run every time the user presses or releases a key. It captures the same key twice, once when pressed and again when released. While building a product, this logic has to be handled.
- Each listener calls `handleKeyEvent`, which builds an event payload and posts it to the server (`/events`) along with the current `sessionId`.
- Using `{ passive: true }` tells the browser these listeners won’t call `preventDefault`, allowing optimizations.
- On the backend, both sessions and events are stored in MongoDB using PyMongo’s `insert_one`:

---

### 2) MVC Pattern

This Flask app follows a simple MVC structure:

- Model: database access logic and data schemas
- View: HTML templates returned to the browser
- Controller: HTTP request routing and orchestration

Where each lives:

- Model → `models/db.py` plus the service layer in `services/ingestion_service.py`
- View → `templates/index.html`, `templates/dashboard.html`
- Controller → `controllers/api.py` (Flask Blueprint routes)

#### Request/Response flow

- Request enters at the Controller (Blueprint route) → Service → Model (DAO) → MongoDB → back through Service → Controller returns JSON/HTML.

#### Flask setup and Blueprint

- A Blueprint groups related routes; you register it on the Flask app.

```5:9:controllers/api.py
from flask import Blueprint, request, jsonify, render_template
from services.ingestion_service import IngestionService

api_bp = Blueprint('events', __name__)
```

```1:6:app.py
from flask import Flask
from controllers.api import api_bp

app = Flask(__name__)
app.register_blueprint(api_bp)
```

Quick setup steps:

- Create the Flask app (`app.py`).
- Define a Blueprint with routes (`controllers/api.py`).
- Register the Blueprint on the app.
- Run: set `FLASK_APP=app.py` and start the app (or `python app.py`).

#### Database setup (MongoDB)

- In this demo, we've used MongoDB Atlas which also provides a local Compass instance to debug data. Store the `connection string` and `DB name` in `.env` file for security

```8:14:models/db.py
mongo_uri = os.getenv('MONGO_URI')
mongo_db = os.getenv('MONGO_DB')

client = MongoClient(mongo_uri)
db = client[mongo_db]
```

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB=mvc_demo
```

- Ensure MongoDB is running locally, or use MongoDB Atlas and update `MONGO_URI` accordingly.
- Database interactions are performed with PyMongo - a low-level python driver for mongodb.

#### DTO vs DAO (brief)

- Data Transfer Object (DTO): a simple object carrying data between layers. Initializing our JSON data in a class structure and accessing objects can act as DTOs.
- Data Access Object (DAO): an object that encapsulates database operations. Here, `models/db.py` defines `Model`, which acts as a lightweight DAO wrapping collection access (`create`, `find_one`, `find_many`). The service (`IngestionService`) uses this DAO to persist and fetch data without exposing DB details to controllers.

---

### 3) Visualizing with ZingChart (`dashboard.html`)

Fetching aggregated analytics from the backend and render bar and pie charts with ZingChart.


In this demo, we have used the CDN approach. Add the script tag in your HTML before calling `zingchart.render`.

```html
<script src="https://cdn.zingchart.com/zingchart.min.js"></script>
```

you could also use the npm alternative (for a bundled frontend with Vite/Webpack):

```bash
npm install zingchart
```


```50:77:templates/dashboard.html
let barConfig = {
    type: 'bar',
    title: { text: "Top 20 Key frequency" },
    series: [{ values: keyFrequency.values }],
    scaleX:{ labels: keyFrequency.labels, label: { text: "Keys" }},
    scaleY: { label: { text: "Frequency" } }
}

zingchart.render({
    id: "barChart",
    data: barConfig,
    height: 400,
    width: "100%"
})
```

```79:103:templates/dashboard.html
let pieData = keyFrequency.labels.map((label, index) => ({
    text: label,
    values: [keyFrequency.values[index]]
}));

let pieConfig = {
    type: "pie",
    title:{ text: "Key Frequency Distribution" },
    series: pieData,
    plot: { valueBox: { text: "%t: %v (%npv%)", fontSize: 8 } }
}

zingchart.render({
    id: "pieChart",
    data: pieConfig,
    height: 400,
    width: "100%"
})
```

- The controller endpoint `GET /analytics` computes aggregate key frequencies using `IngestionService.get_analytics()`.
- The dashboard fetches this JSON once the DOM is loaded and renders both charts.
- Simple stats (total, unique, mostPressed) are updated alongside the charts.
- Bar chart: Top 20 keys by absolute frequency. The X-axis shows key labels (`keyFrequency.labels`), and the bars visualize the count for each key (`keyFrequency.values`).
- Pie chart: Relative distribution of key presses. Each slice represents a key’s share of total events, with value boxes showing label, count, and percentage (`%t: %v (%npv%)`).

#### Flow

1. `index.html` loads `collector.js` → `init()` posts a session to `/sessions` and attaches keyboard listeners.
2. Each keyboard event is posted to `/events` with the client `sessionId`.
3. Controllers in `controllers/api.py` call `IngestionService`, which persists to Mongo via `models/db.py`.
4. `GET /analytics` api is called fron `dashboard.html` which aggregates key counts; `dashboard.html` uses ZingChart to visualize the data.
