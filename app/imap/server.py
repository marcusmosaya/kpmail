import asyncio
import structlog
from app.config import settings
from app.imap.session import IMAPSession, IMAPState
from app.imap.parser import parse_line
from app.imap.commands.registry import get_command
from app.imap.responses import Response

logger = structlog.get_logger()


class IMAPServer:
    def __init__(self):
        self.clients: dict[str, IMAPSession] = {}

    async def start(self):
        server = await asyncio.start_server(self.handle_client, settings.imap_host, settings.imap_port)
        logger.info("imap_server_started", host=settings.imap_host, port=settings.imap_port)
        async with server:
            await server.serve_forever()

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        client_addr = writer.get_extra_info("peername")
        session_id = f"{client_addr[0]}:{client_addr[1]}"
        logger.info("imap_client_connected", client=client_addr, session_id=session_id)

        session = IMAPSession(reader=reader, writer=writer)
        self.clients[session_id] = session

        try:
            await session.send_line("* OK IMAP4rev1 Server Ready")
            while True:
                if session.pending_literal:
                    literal_size = session.pending_literal["literal_size"]
                    literal_data = await reader.readexactly(literal_size)
                    session.pending_literal = None
                    if session.pending_args:
                        cmd = get_command(session.pending_args.get("command", ""))
                        if cmd:
                            response = await cmd.execute(session, session.pending_args.get("args", []), {"data": literal_data})
                            await session.send(response.encode("utf-8"))
                            session.pending_args = None
                            if "BYE" in response:
                                break
                        else:
                            await session.send_line("* BAD Unknown command")
                            session.pending_args = None
                    continue

                line_bytes = await reader.readline()
                if not line_bytes:
                    break
                line = line_bytes.decode("utf-8", errors="replace").strip()
                if not line:
                    continue

                parsed = parse_line(line)
                if parsed is None:
                    await session.send_line("* BAD Invalid command syntax")
                    continue

                if parsed.get("literal"):
                    session.pending_literal = parsed["literal"]
                    session.pending_args = parsed
                    await session.send_line(f"+ Ready for {parsed['literal']['literal_size']} octets")
                    continue

                cmd_name = parsed.get("command", "")
                cmd = get_command(cmd_name)
                if cmd is None:
                    await session.send_line(f"{parsed['tag']} BAD Unknown command")
                    continue

                response = await cmd.execute(session, parsed.get("args", []), parsed.get("literal"))
                await session.send(response.encode("utf-8"))

                if "BYE" in response:
                    break
        except asyncio.IncompleteReadError:
            pass
        except Exception as e:
            logger.error("imap_client_error", client=client_addr, session_id=session_id, error=str(e))
        finally:
            session.reset()
            self.clients.pop(session_id, None)
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass
            logger.info("imap_client_disconnected", client=client_addr, session_id=session_id)
