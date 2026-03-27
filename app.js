const PLACEHOLDER_COVER = "assets/cover-placeholder.svg";
const LIST_SUGGESTIONS = [
    "combined-print-and-e-book-fiction",
    "combined-print-and-e-book-nonfiction",
    "hardcover-fiction",
    "hardcover-nonfiction",
    "advice-how-to-and-miscellaneous"
];

const queryDefinitions = [
    {
        id: "all-books",
        menuLabel: "1) Libros totales",
        title: "Libros totales (overview)",
        description: "Trae todos los libros del dia y sus datos principales.",
        endpoint: "GET /api/books",
        fields: [
            {
                name: "published_date",
                label: "Fecha (opcional)",
                type: "date",
                help: "Formato YYYY-MM-DD. Vacio = fecha mas reciente."
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books",
            params: {
                published_date: values.published_date,
                limit: values.limit
            }
        }),
        validate: (values) => validateOptionalDate(values.published_date),
    },
    {
        id: "by-author",
        menuLabel: "2) Buscar por autor",
        title: "Buscar libros por autor",
        description: "Consulta historial de best sellers filtrando por autor.",
        endpoint: "GET /api/books/author",
        fields: [
            {
                name: "author",
                label: "Autor",
                type: "text",
                required: true,
                placeholder: "Ej: Michael Pollan"
            },
            {
                name: "offset",
                label: "Offset",
                type: "number",
                defaultValue: 0,
                min: 0,
                max: 1000
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books/author",
            params: {
                author: values.author,
                offset: values.offset,
                limit: values.limit
            }
        }),
        validate: (values) => {
            if (!values.author) {
                return "Debes indicar el autor.";
            }
            return null;
        },
    },
    {
        id: "by-category",
        menuLabel: "3) Buscar por categoria",
        title: "Buscar libros por categoria",
        description: "Consulta la lista actual de una categoria especifica.",
        endpoint: "GET /api/books/category",
        fields: [
            {
                name: "list",
                label: "Categoria (list_name_encoded)",
                type: "text",
                required: true,
                defaultValue: "combined-print-and-e-book-fiction",
                suggestions: LIST_SUGGESTIONS
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books/category",
            params: {
                list: values.list,
                limit: values.limit
            }
        }),
        validate: (values) => {
            if (!values.list) {
                return "Debes indicar la categoria.";
            }
            return null;
        },
    },
    {
        id: "by-release-date",
        menuLabel: "4) Buscar por fecha",
        title: "Buscar por fecha de lanzamiento",
        description: "Consulta libros por fecha. Puedes combinar con categoria.",
        endpoint: "GET /api/books/release-date",
        fields: [
            {
                name: "date",
                label: "Fecha (YYYY-MM-DD)",
                type: "date",
                required: true
            },
            {
                name: "list",
                label: "Categoria (opcional)",
                type: "text",
                defaultValue: "",
                suggestions: LIST_SUGGESTIONS
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books/release-date",
            params: {
                date: values.date,
                list: values.list,
                limit: values.limit
            }
        }),
        validate: (values) => {
            if (!values.date) {
                return "Debes indicar una fecha.";
            }
            return validateRequiredDate(values.date);
        },
    },
    {
        id: "by-title",
        menuLabel: "5) Buscar por titulo",
        title: "Buscar libros por titulo",
        description: "Consulta historial de best sellers filtrando por titulo.",
        endpoint: "GET /api/books/title",
        fields: [
            {
                name: "title",
                label: "Titulo",
                type: "text",
                required: true,
                placeholder: "Ej: The Omnivore's Dilemma"
            },
            {
                name: "offset",
                label: "Offset",
                type: "number",
                defaultValue: 0,
                min: 0,
                max: 1000
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books/title",
            params: {
                title: values.title,
                offset: values.offset,
                limit: values.limit
            }
        }),
        validate: (values) => {
            if (!values.title) {
                return "Debes indicar el titulo.";
            }
            return null;
        },
    },
    {
        id: "by-isbn",
        menuLabel: "6) Buscar por ISBN",
        title: "Buscar libros por ISBN",
        description: "Consulta historial de best sellers filtrando por ISBN.",
        endpoint: "GET /api/books/isbn",
        fields: [
            {
                name: "isbn",
                label: "ISBN",
                type: "text",
                required: true,
                placeholder: "Ej: 9781594206273"
            },
            {
                name: "offset",
                label: "Offset",
                type: "number",
                defaultValue: 0,
                min: 0,
                max: 1000
            },
            {
                name: "limit",
                label: "Maximo de resultados",
                type: "number",
                defaultValue: 40,
                min: 1,
                max: 100
            }
        ],
        buildRequest: (values) => ({
            path: "/api/books/isbn",
            params: {
                isbn: values.isbn,
                offset: values.offset,
                limit: values.limit
            }
        }),
        validate: (values) => {
            if (!values.isbn) {
                return "Debes indicar el ISBN.";
            }
            return null;
        },
    }
];

const menuElement = document.getElementById("menu");
const queryTitle = document.getElementById("queryTitle");
const queryDescription = document.getElementById("queryDescription");
const queryEndpoint = document.getElementById("queryEndpoint");
const queryForm = document.getElementById("queryForm");
const runButton = document.getElementById("runBtn");
const statusElement = document.getElementById("status");
const resultsElement = document.getElementById("results");
const installButton = document.getElementById("installBtn");
const keyStateElement = document.getElementById("keyState");

let activeQuery = queryDefinitions[0];
let installPromptEvent = null;

initializeApp();

function initializeApp() {
    renderMenu();
    setActiveQuery(queryDefinitions[0].id);

    runButton.addEventListener("click", runActiveQuery);
    installButton?.addEventListener("click", installPwa);

    registerServiceWorker();
    setupInstallPrompt();
    checkServerHealth();
}

function renderMenu() {
    menuElement.innerHTML = "";
    queryDefinitions.forEach((query) => {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = query.menuLabel;
        button.dataset.queryId = query.id;
        button.addEventListener("click", () => setActiveQuery(query.id));
        menuElement.appendChild(button);
    });
}

function setActiveQuery(queryId) {
    const selected = queryDefinitions.find((query) => query.id === queryId);
    if (!selected) {
        return;
    }

    activeQuery = selected;
    queryTitle.textContent = selected.title;
    queryDescription.textContent = selected.description;
    queryEndpoint.textContent = selected.endpoint;

    Array.from(menuElement.querySelectorAll("button")).forEach((button) => {
        button.classList.toggle("active", button.dataset.queryId === queryId);
    });

    renderQueryForm(selected.fields);
    renderEmptyResults("Completa los parametros y pulsa \"Consultar endpoint\".");
}

function renderQueryForm(fields) {
    queryForm.innerHTML = "";
    fields.forEach((field) => {
        const wrapper = document.createElement("div");
        wrapper.className = "field";

        const label = document.createElement("label");
        label.setAttribute("for", field.name);
        label.textContent = field.label;

        const input = document.createElement("input");
        input.id = field.name;
        input.name = field.name;
        input.type = field.type || "text";

        if (field.placeholder) {
            input.placeholder = field.placeholder;
        }
        if (field.required) {
            input.required = true;
        }
        if (field.defaultValue !== undefined) {
            input.value = String(field.defaultValue);
        }
        if (field.min !== undefined) {
            input.min = String(field.min);
        }
        if (field.max !== undefined) {
            input.max = String(field.max);
        }

        if (field.suggestions?.length) {
            const listId = `${field.name}-suggestions`;
            input.setAttribute("list", listId);
            const dataList = document.createElement("datalist");
            dataList.id = listId;
            field.suggestions.forEach((value) => {
                const option = document.createElement("option");
                option.value = value;
                dataList.appendChild(option);
            });
            wrapper.append(label, input, dataList);
        } else {
            wrapper.append(label, input);
        }

        if (field.help) {
            const help = document.createElement("small");
            help.textContent = field.help;
            wrapper.appendChild(help);
        }

        queryForm.appendChild(wrapper);
    });
}

function readFormValues(fields) {
    const values = {};
    fields.forEach((field) => {
        const input = queryForm.elements.namedItem(field.name);
        if (!input) {
            values[field.name] = undefined;
            return;
        }
        const rawValue = String(input.value || "").trim();
        if (field.type === "number") {
            values[field.name] = rawValue === "" ? field.defaultValue : Number(rawValue);
            return;
        }
        values[field.name] = rawValue;
    });
    return values;
}

async function runActiveQuery() {
    const values = readFormValues(activeQuery.fields);
    const validationError = activeQuery.validate?.(values);
    if (validationError) {
        setStatus(validationError, "error");
        return;
    }

    setLoadingState(true);
    setStatus("Consultando endpoint...", "loading");

    try {
        const request = activeQuery.buildRequest(values);
        const payload = await fetchFromApi(request.path, request.params);

        const books = Array.isArray(payload.books) ? payload.books : [];
        const normalizedCards = books.map((book) => toCardModel(book));
        renderCards(normalizedCards, "No se encontraron resultados.");

        const total = payload.total_before_limit ? ` de ${payload.total_before_limit}` : "";
        setStatus(`Consulta completada. Resultados: ${books.length}${total}.`, "success");
    } catch (error) {
        renderEmptyResults("No se pudo completar la consulta.");
        setStatus(error.message || "Error inesperado.", "error");
    } finally {
        setLoadingState(false);
    }
}

async function fetchFromApi(path, params) {
    const url = new URL(path, window.location.origin);
    Object.entries(params || {}).forEach(([key, value]) => {
        if (value === undefined || value === null || value === "") {
            return;
        }
        url.searchParams.set(key, String(value));
    });

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 15000);
    let response;
    let payload;

    try {
        response = await fetch(url, {
            method: "GET",
            headers: { Accept: "application/json" },
            signal: controller.signal
        });
    } catch (error) {
        if (error.name === "AbortError") {
            throw new Error("Tiempo de espera agotado. Intenta de nuevo.");
        }
        throw new Error("No se pudo conectar con el servidor local.");
    } finally {
        clearTimeout(timeoutId);
    }

    try {
        payload = await response.json();
    } catch {
        throw new Error(`Respuesta invalida del servidor (HTTP ${response.status}).`);
    }

    if (!response.ok || payload.status !== "OK") {
        throw new Error(payload.message || `Error HTTP ${response.status}.`);
    }

    return payload;
}

function toCardModel(book) {
    const image = String(book.book_image || "").trim() || PLACEHOLDER_COVER;
    const link = String(book.amazon_url || book.review_url || "").trim();
    const rank = book.rank ?? "N/D";
    const weeks = book.weeks_on_list ?? "N/D";

    return {
        title: book.title || "Titulo no disponible",
        subtitle: book.author || "Autor no disponible",
        description: book.description || "Sin descripcion.",
        image,
        meta: [
            `Categoria: ${book.list_name || "N/D"}`,
            `Fecha: ${book.published_date || book.bestsellers_date || "N/D"}`,
            `Rank: ${rank} | Semanas: ${weeks}`
        ],
        link: link
            ? {
                href: link,
                label: "Abrir enlace"
            }
            : null
    };
}

function renderCards(cards, emptyMessage) {
    if (!cards.length) {
        renderEmptyResults(emptyMessage || "Sin resultados para mostrar.");
        return;
    }

    resultsElement.innerHTML = "";
    cards.forEach((card, index) => {
        const article = document.createElement("article");
        article.className = "result-card";
        article.style.setProperty("--delay", String(index));

        const image = document.createElement("img");
        image.className = "card-media";
        image.src = card.image || PLACEHOLDER_COVER;
        image.alt = `Portada de ${card.title}`;
        image.loading = "lazy";
        image.onerror = () => {
            image.src = PLACEHOLDER_COVER;
        };

        const body = document.createElement("div");
        body.className = "card-body";

        const title = document.createElement("h3");
        title.textContent = card.title;
        body.appendChild(title);

        const subtitle = document.createElement("p");
        subtitle.className = "card-subtitle";
        subtitle.textContent = card.subtitle || "Autor no disponible";
        body.appendChild(subtitle);

        const description = document.createElement("p");
        description.className = "card-description";
        description.textContent = card.description;
        body.appendChild(description);

        if (Array.isArray(card.meta) && card.meta.length) {
            const meta = document.createElement("div");
            meta.className = "meta";
            card.meta.forEach((line) => {
                const span = document.createElement("span");
                span.textContent = line;
                meta.appendChild(span);
            });
            body.appendChild(meta);
        }

        if (card.link?.href) {
            const link = document.createElement("a");
            link.className = "card-link";
            link.href = card.link.href;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = card.link.label || "Abrir enlace";
            body.appendChild(link);
        }

        article.append(image, body);
        resultsElement.appendChild(article);
    });
}

function renderEmptyResults(message) {
    resultsElement.innerHTML = "";
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = message;
    resultsElement.appendChild(empty);
}

function setLoadingState(isLoading) {
    runButton.disabled = isLoading;
    runButton.textContent = isLoading ? "Consultando..." : "Consultar endpoint";
}

function setStatus(message, tone = "info") {
    statusElement.className = `status ${tone}`;
    statusElement.textContent = message;
}

async function checkServerHealth() {
    try {
        const response = await fetch("/api/health", { headers: { Accept: "application/json" } });
        const payload = await response.json();
        if (payload.has_nyt_api_key) {
            keyStateElement.textContent = "NYT_API_KEY detectada en el servidor.";
            keyStateElement.className = "api-key-hint ok";
        } else {
            keyStateElement.textContent = "Falta NYT_API_KEY. Define la variable para habilitar consultas.";
            keyStateElement.className = "api-key-hint warn";
            setStatus("Define NYT_API_KEY en el servidor para habilitar los endpoints.", "error");
        }
    } catch {
        keyStateElement.textContent = "No se pudo verificar el estado del servidor.";
        keyStateElement.className = "api-key-hint warn";
    }
}

function setupInstallPrompt() {
    window.addEventListener("beforeinstallprompt", (event) => {
        event.preventDefault();
        installPromptEvent = event;
        if (installButton) {
            installButton.hidden = false;
        }
    });

    window.addEventListener("appinstalled", () => {
        if (installButton) {
            installButton.hidden = true;
        }
        installPromptEvent = null;
        setStatus("PWA instalada correctamente.", "success");
    });
}

async function installPwa() {
    if (!installPromptEvent) {
        setStatus("El navegador no permite instalacion en este momento.", "info");
        return;
    }
    installPromptEvent.prompt();
    await installPromptEvent.userChoice;
    installPromptEvent = null;
    installButton.hidden = true;
}

function registerServiceWorker() {
    if (!("serviceWorker" in navigator)) {
        return;
    }

    window.addEventListener("load", async () => {
        try {
            await navigator.serviceWorker.register("service-worker.js");
        } catch {
            setStatus("No se pudo registrar el service worker.", "error");
        }
    });
}

function validateOptionalDate(value) {
    if (!value) {
        return null;
    }
    return validateRequiredDate(value);
}

function validateRequiredDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
        return "Fecha invalida. Usa formato YYYY-MM-DD.";
    }
    const parsed = new Date(`${value}T00:00:00`);
    if (Number.isNaN(parsed.getTime())) {
        return "Fecha invalida. Usa formato YYYY-MM-DD.";
    }
    return null;
}
