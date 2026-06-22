import traceback


class Logger:
    def __init__(self, path: str):
        self.file = open(path, "a")
        self.seen: set[str] = set()

    def log(self, program: str, error: Exception):
        if isinstance(error, str):
            key = error + program

        else:
            tb = traceback.format_exception(error)
            key = type(error).__name__ + tb[-2]

        if key in self.seen:
            return
        
        self.seen.add(key)
        header = error if isinstance(error, str) else f"{type(error).__name__}\n{tb[-2]}"
        self.file.write(f"--- {header} ---\n{program}\n\n")
        self.file.flush()

    def close(self):
        self.file.close()
