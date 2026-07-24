import os
import json
from openai import OpenAI

# 1. Initialize Client for Free API
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)

# 2. Define Function Calling Tool (from Guide Section 5.2)
tools = [{
    "type": "function",
    "function": {
        "name": "create_support_ticket",
        "description": "Create a support ticket for complex issues requiring human escalation",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short title of issue"},
                "description": {"type": "string", "description": "Detailed description"},
                "priority": {"type": "string", "enum": ["low", "medium", "high"]}
            },
            "required": ["title", "description"]
        }
    }
}]

# 3. System Persona Prompt
SYSTEM_PROMPT = "You are a customer support bot for TechCorp. Answer queries or escalate using create_support_ticket."
conversation = [{"role": "system", "content": SYSTEM_PROMPT}]

def chat(user_input):
    conversation.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=conversation,
        tools=tools
    )

    msg = response.choices[0].message

    # Handle Tool Use / Escalation
    if msg.tool_calls:
        tool_call = msg.tool_calls[0]
        args = json.loads(tool_call.function.arguments)
        print(f"\n[ACTION TRIGGERED] Created Ticket: '{args.get('title')}' (Priority: {args.get('priority', 'medium')})\n")
        return "I have created a support ticket for our human team to review."

    conversation.append({"role": "assistant", "content": msg.content})
    return msg.content

# 4. Interactive Console Loop on iPhone
print("=== TechCorp Support Bot Active ===")
while True:
    user_msg = input("\nYou: ")
    if user_msg.lower() in ["exit", "quit"]:
        break
    reply = chat(user_msg)
    print(f"Bot: {reply}")
