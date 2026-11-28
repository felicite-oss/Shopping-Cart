import sys

import reflex as rx
from reflex import constants

# Windows can reject the generated react-router launcher. Use its Node entry point.
if sys.platform == "win32":
    router_cli = "node ./node_modules/@react-router/dev/bin.cjs"
    constants.PackageJson.Commands.DEV = f"{router_cli} dev --host"
    constants.PackageJson.Commands.EXPORT = f"{router_cli} build"

config = rx.Config(
    app_name="reflex_inventory",
    db_url="sqlite:///reflex.db",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(),
    ]
)