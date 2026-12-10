def format_ticket(ticket_id: int, issue: str) -> str:
    """Format a sample IT support ticket summary."""
    return f"[Ticket #{ticket_id}] {issue}"


def main() -> None:
    print("Welcome to our Hackathon")
    print("IT Ticket Resolution Assistant")
    print(format_ticket(101, "VPN connection keeps dropping"))


if __name__ == "__main__":
    main()
