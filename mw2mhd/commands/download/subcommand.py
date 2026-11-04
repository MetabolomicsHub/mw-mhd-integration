import click


class DownloadSubcommand(click.Command):
    """Show options inherited from the download group in subcommand help."""

    inherited_option_names = {"username", "password", "mw_server_url"}

    def format_options(
        self, ctx: click.Context, formatter: click.HelpFormatter
    ) -> None:
        super().format_options(ctx, formatter)

        if ctx.parent is None:
            return

        inherited_options = [
            record
            for parameter in ctx.parent.command.params
            if isinstance(parameter, click.Option)
            and parameter.name in self.inherited_option_names
            if (record := parameter.get_help_record(ctx.parent)) is not None
        ]
        if inherited_options:
            with formatter.section("Download options (place before subcommand)"):
                formatter.write_dl(inherited_options)
