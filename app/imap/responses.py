import structlog

logger = structlog.get_logger()


class Response:
    @staticmethod
    def ok(tag: str, message: str) -> str:
        return f"{tag} OK {message}\r\n"

    @staticmethod
    def no(tag: str, message: str) -> str:
        return f"{tag} NO {message}\r\n"

    @staticmethod
    def bad(tag: str, message: str) -> str:
        return f"{tag} BAD {message}\r\n"

    @staticmethod
    def untagged(message: str) -> str:
        return f"* {message}\r\n"

    @staticmethod
    def continuation(message: str = "+ Ready for additional command text") -> str:
        return f"+ {message}\r\n"

    @staticmethod
    def bye(message: str) -> str:
        return f"* BYE {message}\r\n"

    @staticmethod
    def capability(capabilities: list) -> str:
        caps = " ".join(capabilities)
        return f"* CAPABILITY {caps}\r\n"

    @staticmethod
    def flags(flags: list) -> str:
        flags_str = " ".join(flags)
        return f"* FLAGS ({flags_str})\r\n"

    @staticmethod
    def exists(count: int) -> str:
        return f"* {count} EXISTS\r\n"

    @staticmethod
    def recent(count: int) -> str:
        return f"* {count} RECENT\r\n"

    @staticmethod
    def ok_resp(tag: str, message: str) -> str:
        return f"{tag} OK [{message}] {message}\r\n"
