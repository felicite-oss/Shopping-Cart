import sys
import reflex as rx
from reflex import constants

if sys.platform == "win32":
    router_cli = "node ./node_modules/@react-router/dev/bin.cjs"
    constants.PackageJson.Commands.DEV = f"{router_cli} dev --host"
    constants.PackageJson.Commands.EXPORT = f"{router_cli} build"

config = rx.Config(
    app_name="reflex_inventory",
    env_file=".env",                               # loads REFLEX_SECRET_KEY
    db_url="sqlite:///reflex.db",                  # kept for migrations
    async_db_url="sqlite+aiosqlite:///reflex.db",  # async app
    event_loop_blocking_threshold=0,               # disables dev blocking warnings (use 0.5 to raise threshold instead)
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(
                appearance="dark",
                accent_color="violet",
                gray_color="mauve",
                radius="large",
                panel_background="solid",
                scaling="105%",
            ),
        ),
    ],
)