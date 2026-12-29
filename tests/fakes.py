class FakePopen:
    """Stands in for subprocess.Popen: records every spawned command."""

    def __init__(self):
        self.commands = []

    def __call__(self, command, **kwargs):
        self.commands.append(list(command))
