from app.imap.commands.base import BaseCommand
from app.imap.commands.login import LoginCommand
from app.imap.commands.logout import LogoutCommand
from app.imap.commands.noop import NoopCommand
from app.imap.commands.capability import CapabilityCommand
from app.imap.commands.select import SelectCommand
from app.imap.commands.examine import ExamineCommand
from app.imap.commands.list import ListCommand
from app.imap.commands.fetch import FetchCommand
from app.imap.commands.search import SearchCommand
from app.imap.commands.store import StoreCommand
from app.imap.commands.copy import CopyCommand
from app.imap.commands.move import MoveCommand
from app.imap.commands.expunge import ExpungeCommand
from app.imap.commands.idle import IdleCommand
from app.imap.commands.close import CloseCommand
from app.imap.commands.create import CreateCommand
from app.imap.commands.delete import DeleteCommand
from app.imap.commands.rename import RenameCommand
from app.imap.commands.subscribe import SubscribeCommand
from app.imap.commands.unsubscribe import UnsubscribeCommand
from app.imap.commands.append import AppendCommand


COMMANDS: dict[str, BaseCommand] = {
    "LOGIN": LoginCommand(),
    "LOGOUT": LogoutCommand(),
    "NOOP": NoopCommand(),
    "CAPABILITY": CapabilityCommand(),
    "SELECT": SelectCommand(),
    "EXAMINE": ExamineCommand(),
    "LIST": ListCommand(),
    "FETCH": FetchCommand(),
    "SEARCH": SearchCommand(),
    "STORE": StoreCommand(),
    "COPY": CopyCommand(),
    "MOVE": MoveCommand(),
    "EXPUNGE": ExpungeCommand(),
    "IDLE": IdleCommand(),
    "CLOSE": CloseCommand(),
    "CREATE": CreateCommand(),
    "DELETE": DeleteCommand(),
    "RENAME": RenameCommand(),
    "SUBSCRIBE": SubscribeCommand(),
    "UNSUBSCRIBE": UnsubscribeCommand(),
    "APPEND": AppendCommand(),
}


def get_command(name: str) -> BaseCommand | None:
    return COMMANDS.get(name.upper())
