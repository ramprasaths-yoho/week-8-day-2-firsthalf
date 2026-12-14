"""Runnable demonstration of short-term and Qdrant long-term agent memory."""
from src.memory_store import FactMemory

class MemoryAgent:
    def __init__(self, store: FactMemory, window_size: int = 4):
        self.store = store
        self.window_size = window_size
        self.messages: list[dict] = []

    def run(self, user_message: str, facts_to_learn: list[str] | None = None) -> str:
        relevant = self.store.search(user_message, limit=3)
        system_prompt = "You are a helpful assistant."
        if relevant:
            system_prompt += "\nRelevant remembered facts:\n" + "\n".join(
                f"- {item['fact']}" for item in relevant
            )
        self.messages.append({"role": "user", "content": user_message})
        self.messages = self.messages[-self.window_size:]
        print("\nSystem prompt:", system_prompt)
        print("Short-term messages retained:", len(self.messages))
        # Offline demonstration: answer using retrieved fact text.
        answer = "I don't have a relevant stored fact yet."
        if relevant:
            answer = "Using remembered context: " + "; ".join(x["fact"] for x in relevant)
        self.messages.append({"role": "assistant", "content": answer})
        self.messages = self.messages[-self.window_size:]
        for fact in (facts_to_learn or [])[:3]:
            fact_id = self.store.add_fact(fact)
            print(f"Stored fact [{fact_id}]: {fact}")
        print("Assistant:", answer)
        return answer

def main():
    store = FactMemory()
    agent = MemoryAgent(store, window_size=4)
    print("=== RUN 1: learn a fact ===")
    agent.run("Remember this for later.", ["The manager is Priya."])
    print("\n=== RUN 2: use the learned fact ===")
    agent.run("Who is the manager?")
    print("\n=== STORED FACTS ===")
    for fact in store.list_facts():
        print(f"{fact['id']} | {fact['fact']} | expires {fact['expires_at']}")
    print("\nCommands: list | delete <fact-id> | quit")
    command = input("> ").strip()
    if command == "list":
        for fact in store.list_facts():
            print(f"{fact['id']} | {fact['fact']}")
    elif command.startswith("delete "):
        store.delete_fact(command.split(maxsplit=1)[1])
        print("Fact deleted.")
    store.close()

if __name__ == "__main__":
    main()
