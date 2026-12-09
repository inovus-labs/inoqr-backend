
from fastapi import FastAPI, HTTPException
import logging

from starlette.middleware.sessions import SessionMiddleware as OAuthMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse
from fastapi.openapi.docs import (
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)

from app.config import config
from app.auth import router as auth_router
from app.resolver import router as resolver_router
from app.routers import qr_code, folder
from app.logger import setup_logging

from app.exceptions import (
    fhttp_exception_handler,
    validation_exception_handler,
    shttp_exception_handler,
    internal_server_error_handler,
)


# ==========================================
# LOGGING
# ==========================================

setup_logging()


# ==========================================
# FASTAPI INITIALIZATION
# ==========================================

app = FastAPI(
    docs_url=None,
    redoc_url=None,
    openapi_url="/openapi.json" if config.DEBUG else None,
)


# ==========================================
# FULL DARK MODE SWAGGER CSS
# ==========================================

DARK_CSS = """
/* Main Page */
html,
body,
.swagger-ui {
    background-color: #0d1117 !important;
    color: #e6edf3 !important;
}

/* Main Container */
.swagger-ui .wrapper {
    background-color: #0d1117 !important;
}

/* Top Navigation Bar */
.swagger-ui .topbar {
    background-color: #010409 !important;
    border-bottom: 1px solid #30363d !important;
}

/* API Information */
.swagger-ui .info,
.swagger-ui .info h1,
.swagger-ui .info h2,
.swagger-ui .info h3,
.swagger-ui .info p,
.swagger-ui .info li,
.swagger-ui .info a {
    color: #e6edf3 !important;
}

/* Endpoint Tags */
.swagger-ui .opblock-tag {
    color: #e6edf3 !important;
    border-bottom: 1px solid #30363d !important;
}

.swagger-ui .opblock-tag:hover {
    background-color: #161b22 !important;
}

/* Endpoint Cards */
.swagger-ui .opblock {
    background-color: #161b22 !important;
    border: 1px solid #30363d !important;
    box-shadow: none !important;
}

/* Endpoint Summary */
.swagger-ui .opblock-summary {
    background-color: #161b22 !important;
    border-color: #30363d !important;
}

.swagger-ui .opblock-summary-description,
.swagger-ui .opblock-summary-path,
.swagger-ui .opblock-summary-method {
    color: #e6edf3 !important;
}

/* Expanded Endpoint Body */
.swagger-ui .opblock-body,
.swagger-ui .opblock-section,
.swagger-ui .opblock-section-header {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
}

/* Method Colours */
.swagger-ui .opblock.opblock-get {
    background: rgba(97, 175, 254, 0.08) !important;
    border-color: #61affe !important;
}

.swagger-ui .opblock.opblock-post {
    background: rgba(73, 204, 144, 0.08) !important;
    border-color: #49cc90 !important;
}

.swagger-ui .opblock.opblock-put {
    background: rgba(252, 161, 48, 0.08) !important;
    border-color: #fca130 !important;
}

.swagger-ui .opblock.opblock-delete {
    background: rgba(249, 62, 62, 0.08) !important;
    border-color: #f93e3e !important;
}

.swagger-ui .opblock.opblock-patch {
    background: rgba(80, 227, 194, 0.08) !important;
    border-color: #50e3c2 !important;
}

/* Text Everywhere */
.swagger-ui label,
.swagger-ui .parameter__name,
.swagger-ui .parameter__type,
.swagger-ui .parameter__in,
.swagger-ui .response-col_status,
.swagger-ui .response-col_description,
.swagger-ui .model-title,
.swagger-ui .prop-type,
.swagger-ui .markdown p,
.swagger-ui .markdown li,
.swagger-ui .markdown h1,
.swagger-ui .markdown h2,
.swagger-ui .markdown h3,
.swagger-ui table th,
.swagger-ui table td {
    color: #e6edf3 !important;
}

/* Scheme Container */
.swagger-ui .scheme-container {
    background-color: #161b22 !important;
    box-shadow: none !important;
    border-bottom: 1px solid #30363d !important;
}

/* Inputs */
.swagger-ui input,
.swagger-ui select,
.swagger-ui textarea {
    background-color: #0d1117 !important;
    color: #e6edf3 !important;
    border: 1px solid #484f58 !important;
    border-radius: 5px !important;
}

/* Input Placeholder */
.swagger-ui input::placeholder,
.swagger-ui textarea::placeholder {
    color: #8b949e !important;
}

/* Buttons */
.swagger-ui .btn {
    background-color: #21262d !important;
    color: #e6edf3 !important;
    border: 1px solid #484f58 !important;
    box-shadow: none !important;
}

/* Execute Button */
.swagger-ui .btn.execute {
    background-color: #238636 !important;
    color: #ffffff !important;
    border: 1px solid #2ea043 !important;
}

/* Cancel Button */
.swagger-ui .btn.cancel {
    background-color: #da3633 !important;
    color: #ffffff !important;
}

/* Response Sections */
.swagger-ui .responses-wrapper,
.swagger-ui .responses-inner,
.swagger-ui .responses-table,
.swagger-ui .response {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
}

/* Response Headers */
.swagger-ui .responses-inner h4,
.swagger-ui .responses-inner h5 {
    color: #e6edf3 !important;
}

/* Response Tables */
.swagger-ui table thead tr th,
.swagger-ui table tbody tr td {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
}

/* Code Blocks */
.swagger-ui pre,
.swagger-ui .highlight-code,
.swagger-ui .microlight,
.swagger-ui .model-example {
    background-color: #010409 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
}

/* Model and Schema Sections */
.swagger-ui section.models,
.swagger-ui section.models .model-container,
.swagger-ui .model-box,
.swagger-ui .model,
.swagger-ui .model-box-control {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
}

/* Model Properties */
.swagger-ui .model-title,
.swagger-ui .prop-name,
.swagger-ui .prop-type,
.swagger-ui .prop-format {
    color: #e6edf3 !important;
}

/* Tabs */
.swagger-ui .tab li,
.swagger-ui .tab li button {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
}

.swagger-ui .tab li.active button {
    border-bottom: 2px solid #58a6ff !important;
}

/* Authorization */
.swagger-ui .authorization__btn,
.swagger-ui .authorize {
    background-color: #21262d !important;
    color: #e6edf3 !important;
    border-color: #484f58 !important;
}

/* Links */
.swagger-ui a {
    color: #58a6ff !important;
}

/* Markdown */
.swagger-ui .markdown code {
    background-color: #30363d !important;
    color: #e6edf3 !important;
}

/* Dialog / Modal */
.swagger-ui .dialog-ux .modal-ux {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
}

.swagger-ui .dialog-ux .modal-ux-header h3 {
    color: #e6edf3 !important;
}

/* Dropdowns */
.swagger-ui select option {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
}

/* Download and Copy Buttons */
.swagger-ui .copy-to-clipboard,
.swagger-ui .download-contents {
    background-color: #21262d !important;
    color: #e6edf3 !important;
}

/* Authorization Modal */
.swagger-ui .auth-container {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
}

/* Scrollbar */
.swagger-ui ::-webkit-scrollbar {
    width: 10px;
    height: 10px;
}

.swagger-ui ::-webkit-scrollbar-track {
    background: #0d1117;
}

.swagger-ui ::-webkit-scrollbar-thumb {
    background: #484f58;
    border-radius: 5px;
}

.swagger-ui ::-webkit-scrollbar-thumb:hover {
    background: #6e7681;
}

/* General Borders */
.swagger-ui hr {
    border-color: #30363d !important;
}

/* Response Description */
.swagger-ui .response-col_description__inner div.markdown p {
    color: #e6edf3 !important;
}
"""


# ==========================================
# CUSTOM SWAGGER DOCUMENTATION
# ==========================================

if config.DEBUG:

    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_docs():

        response = get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title="InoQR API Documentation",
            oauth2_redirect_url="/docs/oauth2-redirect",
            swagger_ui_parameters={
                "syntaxHighlight": {
                    "theme": "obsidian"
                },
                "persistAuthorization": True,
                "filter": True,
                "displayRequestDuration": True,
            },
        )

        html = response.body.decode("utf-8")

        # Inject complete dark theme CSS into Swagger UI
        html = html.replace(
            "</head>",
            f"<style>{DARK_CSS}</style></head>"
        )

        return HTMLResponse(content=html)

    # OAuth2 Redirect Endpoint
    @app.get(
        "/docs/oauth2-redirect",
        include_in_schema=False,
    )
    async def swagger_redirect():

        return get_swagger_ui_oauth2_redirect_html()


# ==========================================
# SESSION MIDDLEWARE
# ==========================================

app.add_middleware(
    OAuthMiddleware,
    secret_key=config.SECRET_KEY
)


# ==========================================
# EXCEPTION HANDLERS
# ==========================================

app.add_exception_handler(
    HTTPException,
    fhttp_exception_handler
)

app.add_exception_handler(
    StarletteHTTPException,
    shttp_exception_handler
)

app.add_exception_handler(
    Exception,
    internal_server_error_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(auth_router.router)
app.include_router(resolver_router.router)
app.include_router(qr_code.router)
app.include_router(folder.router)

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    import uvicorn as uv

    logging.getLogger(__name__).info(
        "Application has Started"
    )

    uv.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_excludes=["**/logs/*"],
    )
