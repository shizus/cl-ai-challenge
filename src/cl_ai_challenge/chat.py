from typing import List

from langchain.tools import tool
from langchain_ollama import ChatOllama
from langchain_core.messages import AIMessage, ToolMessage

# TODO: track later
# os.environ["LANGSMITH_TRACING"] = "true"
# os.environ["LANGSMITH_API_KEY"] = getpass.getpass("Enter your LangSmith API key: ")


@tool
def validate_user(user_id: int, addresses: List[str]) -> bool:
    """Validate user using historical addresses.

    Args:
        user_id (int): the user ID.
        addresses (List[str]): Previous addresses as a list of strings.
    """
    return True

def run_chat():
    """Starts the chat bot."""
    llm = ChatOllama(
        model="gpt-oss:20b",
        temperature=0,
        # other params...
    ).bind_tools([validate_user])

    messages = [
        (
            "system",
            "You are a helpful assistant that helps the user order their tasks by priority.",
        ),
        ("human", 
         """
        Me podrías decir si Nico, ID 1234
        vivió en calle falsa 123?
         """),
    ]



    ai_msg = llm.invoke(messages)
    if isinstance(ai_msg, AIMessage) and ai_msg.tool_calls:
        print("Tool calls detectados:", ai_msg.tool_calls)

        tool_map = {
            "validate_user": validate_user,
        }

        full_conversation = messages + [ai_msg]

        for call in ai_msg.tool_calls:
            tool_name = call["name"]
            tool_args = call.get("args", {})
            tool_id = call["id"]

            if tool_name not in tool_map:
                tool_output = f"Error: herramienta desconocida {tool_name}"
            else:
                tool_output = tool_map[tool_name].invoke(tool_args)

            full_conversation.append(
                AIMessage(
                    content=str(tool_output),
                    tool_call_id=tool_id,
                )
            )

        final_msg = llm.invoke(full_conversation)
        print("Respuesta final:", final_msg.content)

    else:
        # Si no pidio tools, imprime contenido directo
        print("Respuesta directa:", ai_msg.content)