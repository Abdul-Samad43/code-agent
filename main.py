from dotenv import load_dotenv
load_dotenv()
from app.graph import graph

def main():
    task = input("Ask your Code Agent: ")

    initial_state = {
        "messages": [],
        "code": "",
        "test_result": "",
        "error": "",
        "iteration": 0,
        "human_approved": False,
        "task": task,
    }

    # Thread config — MemorySaver ke liye zaruri
    config = {"configurable": {"thread_id": "1"}}

    # First run — human_approval tak
    graph.invoke(initial_state, config=config)

    # Generated code dikhao
    state = graph.get_state(config)
    print("\n--- Generated Code ---")
    print(state.values["code"])
    print("\n--- Test Result ---")
    print(state.values["test_result"])

    # Human se approval lo
    approval = input("\nApprove this code? (yes/no): ").strip().lower()
    human_approved = approval == "yes"

    # Resume karo approval ke saath
    graph.invoke(
        {"human_approved": human_approved},
        config=config
    )

    if human_approved:
        print("\n✅ Code approved and saved!")
    else:
        print("\n❌ Code rejected!")

if __name__ == "__main__":
    main()