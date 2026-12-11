import sys
import reflex as rx
from reflex import constants

if sys.platform == "win32":
    router_cli = "node ./node_modules/@react-router/dev/bin.cjs"
    constants.PackageJson.Commands.DEV = f"{router_cli} dev --host"
    constants.PackageJson.Commands.EXPORT = f"{router_cli} build"

config = rx.Config(
    app_name="reflex_inventory",
    db_url="sqlite:///reflex.db",               # Kept for migrations
    async_db_url="sqlite+aiosqlite:///reflex.db", # Added for async app
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(),
    ],
)